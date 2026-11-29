from __future__ import annotations

import json
import os
import re
from functools import lru_cache
from typing import Any, Dict, Mapping

try:
    from google import genai
except ImportError:  # pragma: no cover - optional dependency for stub mode
    genai = None

from whyline.config import settings
from whyline.prebuilt import denver_today
from whyline.semantics.dbt_artifacts import ModelInfo
from whyline.sql_guardrails import CTE_PATTERN, is_extract_from, is_unnest


def build_schema_brief(models: Mapping[str, ModelInfo], *, max_columns: int | None = None) -> str:
    """Condense model metadata for prompt conditioning."""

    lines: list[str] = []
    for model in sorted(models.values(), key=lambda m: m.name):
        description = (model.description or "")[:80]
        # Types tell the model a DATE from a TIMESTAMP, which date filters depend on.
        column_names = ", ".join(
            f"{name} {info.type}" if info.type else name
            for name, info in list(model.columns.items())[:max_columns]
        )
        line = f"{model.name}: {description} | cols: {column_names}"
        lines.append(line.strip())
    return "\n".join(lines)


def build_prompt(question: str, filters: Mapping[str, Any] | None, schema_brief: str) -> str:
    filters = filters or {}
    filters_serialized = json.dumps(filters, indent=2, sort_keys=True) if filters else "{}"
    # A model-written window (e.g. the last 30 days) contradicted the user's dates, which the API
    # also injects. Asking for exactly the injected predicate lets _add_filter_clauses skip its copy.
    start, end = filters.get("start_date"), filters.get("end_date")
    today = denver_today()
    if start and end:
        dates_rule = (
            "- The user picked dates. On tables with service_date_mst, filter with exactly "
            f"service_date_mst BETWEEN DATE '{start}' AND DATE '{end}' and no other date window.\n"
        )
    else:
        dates_rule = "- Honor recency cues by filtering service_date_mst within 30-90 days when appropriate.\n"
    return (
        "You are a SQL generation assistant for the WhyLine Denver transit analytics platform.\n"
        "You may query ONLY these models:\n"
        f"{schema_brief}\n\n"
        "Return a JSON object with keys 'sql' and 'explanation'.\n"
        "- 'sql' must contain a single BigQuery Standard SQL SELECT statement.\n"
        "- Do not include semicolons or additional statements.\n"
        "- 'explanation' must be 2-3 succinct sentences for non-technical transit stakeholders,\n"
        "  describing what insights the query surfaces and why it matters.\n"
        "- All FROM/JOIN sources must come from the allow-listed models; derive comparisons using CTEs or subqueries built on those tables.\n"
        "- Keep results under 5,000 rows.\n"
        f"{dates_rule}"
        # The model had no calendar: asked about "yesterday" it guessed the end of the user's dates
        f"- Today in Denver is {today.isoformat()}. Count relative days (yesterday, last week) from it; "
        "the nightly tables hold complete days through yesterday, and today's rows are partial.\n"
        "- Treat the user filters below as scalar values only—never reference them as tables or views.\n"
        "- Do not invent placeholder tables (e.g., filters, zero, baseline); name any CTEs you create based on the metrics being calculated.\n"
        "- When analyzing crash trends described as 'this month', 'recent', or 'last few days', default to window_days = 30 on mart_crash_proximity_by_stop and anchor comparisons on the latest as_of_date values.\n"
        "- Prefer analytic window functions such as LAG() and ROW_NUMBER() to calculate change over time instead of fabricating previous_* tables.\n"
        "- Include severity metrics (fatal and severe crash counts) alongside total crashes when the question focuses on risk or hotspots.\n"
        "- Reliability changed method on 2026-10-29: rows before it have data_version NULL and count on-time differently. Never average or compare pct_on_time across the two; add data_version IS NOT NULL unless the question is about history before then.\n"
        "- Live questions (right now, currently, at the moment, live, still running, in the last hour) use the live views: mart_vehicles_now (one row per vehicle seen in the last 45 minutes, with route, position and minutes_ago) and mart_stop_visits_recent (stop visits from the last 2 hours with delay and is_on_time). They trail real time by 15 to 30 minutes; say so in the explanation. Never filter them by date, and never use the nightly marts for live questions. Routes running now: COUNT(DISTINCT vehicle_id) by route_id WHERE route_id IS NOT NULL.\n"
        "- Return the coverage column with a rate (n_trips_with_data or pct_trips_with_data for crowding, n_predictions for prediction accuracy, n_observable for missed trips), so a share is never read without its base.\n"
        "- Report cards for one stop or route (how is it doing overall) read mart_stop_scorecard or mart_route_scorecard: one row per current stop or route over the last 28 days.\n"
        "- mart_stop_walk_safety, mart_micromobility_access_by_stop and mart_service_equity_by_group cover stops inside Denver only; mart_job_access_by_tract is one row per census tract (geoid) and departure_window, not per stop.\n"
        "- Service alerts (mart_alerts_by_route_day, mart_stop_closures) start on 2026-11-02 and describe what RTD announced, not what happened. Stops closed now: is_closure AND is_active_now.\n"
        "- mart_reported_vs_measured_by_month: compare only rows where rtd_pct_on_time and whyline_pct_on_time are both not null. RTD publishes about two months late and WhyLine measures from 2026-10-29, so the explanation must say the result is empty until a month has both.\n"
        "- When ranking by a metric (worst, best, fewest, most), exclude rows where that metric is NULL.\n"
        "- Category values: mart_job_access_by_tract.departure_window is weekday_am_peak, weekday_midday, weekday_evening or saturday_midday; mart_micromobility_access_by_stop has day_type weekday or weekend and period early, am_peak, midday, pm_peak, evening or night; mart_weather_impacts_hourly.factor is precipitation, snowfall or temperature with level none, light, moderate or heavy (precipitation), not_snowing or snowing, or below_-10, -10_to_0, 0_to_30 or 30_plus (temperature, degrees C); mart_service_equity_by_group.group_type is disproportionately_impacted (impacted, not_impacted) or doti_equity_group (1 to 6); mart_reported_vs_measured_by_month.service is all_bus, light_rail, commuter_rail_abg or commuter_rail_n; alert effect is NO_SERVICE, DETOUR, OTHER_EFFECT or UNKNOWN_EFFECT; mart_ridership_by_mode_month.mode_group is Bus or Rail and mode_name is Bus, Light rail, Commuter rail, Demand response or Vanpool.\n"
        "- mart_ridership_by_mode_month boardings are monthly unlinked trips by mode from the National Transit Database, about two months behind; there are no boardings by route or stop.\n\n"
        f"Question: {question}\n"
        "User filters (values only):\n"
        f"{filters_serialized}\n"
    )


def call_provider(prompt: str) -> Dict[str, str]:
    provider = os.getenv("LLM_PROVIDER", "stub").lower()

    if provider == "gemini":
        return _gemini_response(prompt)

    if provider in {"stub", "default"}:
        return _stubbed_response(prompt)

    raise NotImplementedError(f"LLM provider '{provider}' is not implemented yet.")


@lru_cache(maxsize=1)
def _gemini_client():
    if genai is None:
        raise RuntimeError("google-genai is not installed. Install requirements.txt to use Gemini.")

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("LLM_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in the environment.")

    return genai.Client(api_key=api_key)


def _gemini_response(prompt: str) -> Dict[str, str]:
    response = _gemini_client().models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"), contents=prompt
    )

    text = getattr(response, "text", None)
    if not text and hasattr(response, "candidates"):
        parts = []
        for candidate in response.candidates or []:
            content = getattr(candidate, "content", None)
            if not content:
                continue
            for part in getattr(content, "parts", []):
                part_text = getattr(part, "text", None)
                if part_text:
                    parts.append(part_text)
        text = "\n".join(parts)

    if not text:
        raise RuntimeError("Gemini returned an empty response.")

    payload = _strip_code_fence(text)
    data = _parse_response_payload(payload)
    return data


def _strip_code_fence(text: str) -> str:
    """Remove markdown code fences and language hints from model output."""

    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned[3:]
        if "\n" in cleaned:
            _language, cleaned = cleaned.split("\n", 1)
        else:
            cleaned = ""
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    return cleaned.strip().strip("`")


def _parse_response_payload(payload: str) -> Dict[str, str]:
    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:  # pragma: no cover - defensive branch
        raise RuntimeError(f"Gemini response was not valid JSON: {exc}") from exc

    sql = _strip_code_fence(data.get("sql") or "").strip()
    explanation = (data.get("explanation") or "").strip()
    if not sql:
        raise RuntimeError("Gemini response missing 'sql'.")
    if not explanation:
        explanation = "Generated by Gemini."
    return {"sql": sql, "explanation": explanation}


def _stubbed_response(prompt: str) -> Dict[str, str]:
    lower_prompt = prompt.lower()
    if "worst" in lower_prompt and "route" in lower_prompt:
        return {
            "sql": (
                "SELECT route_id,\n"
                "       AVG(1 - pct_on_time) AS avg_delay_ratio,\n"
                "       AVG(mean_delay_sec) AS avg_delay_seconds\n"
                "FROM mart_reliability_by_route_day\n"
                "WHERE service_date_mst >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)\n"
                "GROUP BY route_id\n"
                "ORDER BY avg_delay_ratio DESC\n"
                "LIMIT 10"
            ),
            "explanation": (
                "Finds the ten routes with the most severe delays over the past month, "
                "highlighting where riders feel the biggest pain today."
            ),
        }
    return {
        "sql": ("SELECT *\n" "FROM mart_access_score_by_stop\n" "LIMIT 100"),
        "explanation": "Default stub query returning access scores.",
    }


TABLE_PATTERN = re.compile(
    r"\b(?P<clause>FROM|JOIN)\s+"
    r"(?P<table>(?:`[^`]+`|[\w-]+)(?:\.(?:`[^`]+`|[\w-]+)){0,2})"
    r"(?P<alias>\s+AS\s+\w+|\s+\w+)?",
    re.IGNORECASE,
)


def qualify_tables(sql: str, models: Mapping[str, ModelInfo]) -> str:
    """Write bare mart names as `project.mart_dataset.table`; CTEs and qualified names stay."""
    cte_names = {name.strip("`").lower() for name in CTE_PATTERN.findall(sql)}

    def replacer(match: re.Match[str]) -> str:
        if is_extract_from(sql, match.start()):
            return match.group(0)
        table_token = match.group("table")
        if is_unnest(sql, table_token, match.end("table")):
            return match.group(0)
        alias = match.group("alias") or ""
        raw_table = table_token.strip("`")
        if raw_table.lower() in cte_names:
            return match.group(0)
        if "." in raw_table:
            return match.group(0)
        model = models.get(raw_table)
        table_name = model.name if model else raw_table
        qualified = f"`{settings.GCP_PROJECT_ID}.{settings.BQ_DATASET_MART}.{table_name}`"
        return f"{match.group('clause')} {qualified}{alias}"

    return TABLE_PATTERN.sub(replacer, sql)


__all__ = [
    "qualify_tables",
    "build_prompt",
    "build_schema_brief",
    "call_provider",
]
