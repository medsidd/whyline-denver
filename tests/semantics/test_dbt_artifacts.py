from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from whyline.semantics.dbt_artifacts import DbtArtifacts
from whyline.sync.constants import ALLOWLISTED_MARTS, LIVE_MARTS

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def artifacts(tmp_path_factory) -> DbtArtifacts:
    target_path = tmp_path_factory.mktemp("dbt-artifacts")
    project = Path(__file__).resolve().parents[2] / "dbt"
    # Parse real model definitions offline; never reuse the checked-in runtime snapshot.
    (target_path / "profiles.yml").write_text(
        "whyline_denver:\n  target: test\n  outputs:\n    test:\n"
        "      type: bigquery\n      method: oauth\n"
        "      project: offline-test\n      dataset: test\n"
    )
    env = {
        **os.environ,
        "DBT_SEND_ANONYMOUS_USAGE_STATS": "false",
        "GCP_PROJECT_ID": "offline-test",
        "BQ_DATASET_RAW": "raw_test",
        "BQ_DATASET_STG": "stg_test",
        "BQ_DATASET_MART": "mart_test",
    }
    result = subprocess.run(  # noqa: S603
        [
            sys.executable,
            "-m",
            "dbt.cli.main",
            "parse",
            "--project-dir",
            str(project),
            "--profiles-dir",
            str(target_path),
            "--target-path",
            str(target_path),
            "--log-path",
            str(target_path / "logs"),
            "--no-partial-parse",
            "--target",
            "test",
        ],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    # A minimal catalog fixture exercises warehouse type merging without contacting BQ: one
    # documented column is missing from the table, and one table column is undocumented.
    (target_path / "catalog.json").write_text(
        json.dumps(
            {
                "nodes": {
                    "model.previous_project.mart_reliability_by_route_day": {
                        "columns": {
                            "route_id": {"type": "STRING", "index": 2},
                            "service_date_mst": {"type": "DATE", "index": 1},
                            "added_in_sql_only": {"type": "INT64", "index": 3, "comment": "c"},
                        }
                    }
                }
            }
        )
    )
    loader = DbtArtifacts(target_path=target_path)
    loader.load_artifacts()
    return loader


def test_every_allowlisted_mart_is_exposed(artifacts: DbtArtifacts) -> None:
    # Each allowlisted or live mart must also set meta.allow_in_app, or the app silently drops it.
    assert set(artifacts.allowed_models()) == set(ALLOWLISTED_MARTS) | set(LIVE_MARTS)


def test_live_marts_are_never_exported() -> None:
    # Live views change every 15 minutes; a nightly Parquet copy would be stale and misleading.
    assert not set(LIVE_MARTS) & set(ALLOWLISTED_MARTS)


def test_columns_and_descriptions_loaded(artifacts: DbtArtifacts) -> None:
    models = artifacts.allowed_models()
    reliability = models["mart_reliability_by_route_day"]
    assert reliability.description
    columns = reliability.columns
    assert "service_date_mst" in columns
    assert columns["service_date_mst"].type in {"DATE", "DATE32"}
    assert "route_id" in columns
    assert columns["route_id"].description


def test_catalog_sets_the_columns(artifacts: DbtArtifacts) -> None:
    columns = artifacts.allowed_models()["mart_reliability_by_route_day"].columns
    # Table order from the catalog; a documented column the table lacks is dropped.
    assert list(columns) == ["service_date_mst", "route_id", "added_in_sql_only"]
    assert columns["added_in_sql_only"].description == "c"


def test_model_without_catalog_entry_keeps_documented_columns(artifacts: DbtArtifacts) -> None:
    columns = artifacts.allowed_models()["mart_route_scorecard"].columns
    assert "pct_on_time" in columns
    assert columns["pct_on_time"].type is None


def test_schema_brief_names_column_types(artifacts: DbtArtifacts) -> None:
    from whyline.llm import build_schema_brief

    brief = build_schema_brief(artifacts.allowed_models())
    line = next(x for x in brief.splitlines() if x.startswith("mart_reliability_by_route_day:"))
    assert line.endswith("cols: service_date_mst DATE, route_id STRING, added_in_sql_only INT64")
    scorecard = next(x for x in brief.splitlines() if x.startswith("mart_route_scorecard:"))
    assert ", pct_on_time," in scorecard  # untyped without a catalog entry


def test_committed_catalog_matches_documented_columns(artifacts: DbtArtifacts) -> None:
    # The API image ships dbt/target/catalog.json; a column added to a mart's SQL and YAML
    # reaches the prompt only after `dbt docs generate` refreshes it.
    catalog = json.loads((ROOT / "dbt" / "target" / "catalog.json").read_text())
    tables = {k.split(".")[-1]: set(v["columns"]) for k, v in catalog["nodes"].items()}
    stale = {}
    for node in artifacts.manifest["nodes"].values():
        if node.get("resource_type") != "model" or node["name"] not in artifacts.allowed_models():
            continue
        documented = set(node.get("columns") or {})
        table = tables.get(node["name"], set())
        if documented != table:
            stale[node["name"]] = {
                "documented_only": sorted(documented - table),
                "catalog_only": sorted(table - documented),
            }
    assert not stale, f"Regenerate dbt/target/catalog.json (dbt docs generate): {stale}"


def test_app_exposure_lists_every_table_the_app_reads(artifacts: DbtArtifacts) -> None:
    # dbt docs and `dbt ls --select +exposure:whyline_denver_app` use it to show what the app needs.
    exposure = artifacts.manifest["exposures"]["exposure.whyline_denver_dbt.whyline_denver_app"]
    reads = {node.split(".")[-1] for node in exposure["depends_on"]["nodes"]}
    # mart_route_shapes is read by /api/routes/shapes, not by visitor SQL.
    assert reads == set(ALLOWLISTED_MARTS) | set(LIVE_MARTS) | {"mart_route_shapes"}
