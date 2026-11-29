# Questions to investigate

These are suggested workflows, not evidence that named users performed them or that particular local findings have been established. Start with the available dates/source coverage and [metric definitions](METRICS_GLOSSARY.md).

| Audience / question | Starting data | How to interpret it |
|---|---|---|
| Planner: which routes have lower on-time shares? | `mart_reliability_by_route_day` | Compare the same dates, visit counts, and known-delay coverage; trips that never report are unseen, and dates before October 29, 2026 use the older sampled method. |
| Service analyst: where is vehicle spacing inconsistent? | `mart_reliability_by_stop_hour` | Inspect headway matching and observation density; sparse samples may not reconstruct actual service gaps. |
| Advocate: where do service problems overlap with vulnerability? | `mart_priority_hotspots`, `mart_vulnerability_by_stop`, stop-hour reliability | Treat scores as a screening tool. Higher `reliability_score_0_100` means worse reliability; missing components count as zero in priority scoring. |
| Safety analyst: which stops have more nearby crashes? | `mart_crash_proximity_by_stop` | Check `as_of_date`; counts include all qualifying nearby crashes and are not per-rider or transit-causation measures. |
| Infrastructure planner: where is recorded sidewalk length low? | `mart_access_score_by_stop` | Verify inventory coverage, connectivity, crossings, and conditions in a separate review before proposing a walking-access intervention. |
| Journalist: is reliability associated with precipitation? | `mart_weather_impacts`, route-day reliability | Require observed transit/weather overlap and a dry baseline. Use the snow-day flag for snow, not the precipitation categories; averages do not prove causation. |
| Resident: how do observations near my stop vary by hour? | Stop-hour reliability + `mart_gtfs_stops` | Check the stop ID and date range; use an arrival/trip-planning service for current travel decisions. |
| Resident or reporter: how is my stop or route doing overall? | `mart_stop_scorecard`, `mart_route_scorecard` | One row per current stop or route over the last 28 days. Read each share with its count beside it; an empty value means no data, not zero. |
| Safety advocate: which Denver stops sit on high-injury streets or lack curb ramps and sidewalk? | `mart_stop_walk_safety` | Denver stops only. Inventories lag construction, so a missing ramp or sidewalk in the data needs checking on the ground. |
| Rider: which stops are closed or detoured now, and which routes get the most alerts? | `mart_stop_closures`, `mart_alerts_by_route_day` | Alerts start on November 2, 2026 and say what RTD announced, not what happened. |
| Equity analyst: do impacted neighborhoods get less or worse service, and how many jobs can they reach? | `mart_service_equity_by_group`, `mart_job_access_by_tract` | Groups are areas, not people. Job access uses the published schedule, not what ran. |
| Analyst: how does ridership compare with a year ago, and do RTD's on-time figures match ours? | `mart_ridership_by_mode_month`, `mart_reported_vs_measured_by_month` | NTD boardings are monthly unlinked trips by mode, about two months behind. RTD measures on-time differently and its figures don't yet overlap with ours. |
| Planner: is there a scooter or e-bike near each stop for the first or last mile? | `mart_micromobility_access_by_stop` | Denver stops, Veo only, average available vehicles within 200 m by day type and time of day. |

## A reproducible workflow

1. Choose a question and a date range with available data.
2. Load/generate SQL and check its grouping, filters, missingness treatment, and score direction.
3. Run it and inspect table values as well as the chart/map.
4. Check counts, baseline availability, geographic gaps, and possible source selection bias.
5. Save CSV plus the SQL, dates, and freshness/source notes before sharing.

The nine ready-made questions offer a starting point rather than exhaustive analysis; inspect each query before reusing it.

Transit-lane speeds are in the warehouse but not yet in the dashboard, because no lane has opened since the data starts ([coverage](DATA_SOURCES.md)). Fares, passenger counts by stop or trip, causal weather effects, individual rider demographics, and verified accessible walking routes need additional data or methods.
