/** What people can ask about: the landing page's topic list and the dashboard's topics panel. */
export interface Topic {
  name: string;
  /** Tailwind classes for the topic's line color and its light tint */
  line: string;
  tint: string;
  body: string;
  example: string;
  source: string;
}

export const TOPICS: Topic[] = [
  {
    name: "Reliability",
    line: "bg-wl-teal",
    tint: "bg-wl-teal-tint",
    body: "On-time share, waits and bunching, missed trips, crowding, and how far to trust the arrival countdown, by route, stop and hour.",
    example: "Which routes missed the most scheduled trips last week?",
    source: "From RTD GTFS schedules and GTFS-Realtime",
  },
  {
    name: "Weather",
    line: "bg-wl-gold",
    tint: "bg-wl-gold-tint",
    body: "How on-time performance shifts on days with rain or snow, and in the hour it rains, snows or freezes.",
    example: "Do snowy days lower on-time performance on route 0?",
    source: "From NOAA daily observations and Open-Meteo hourly weather at Denver International Airport",
  },
  {
    name: "Safety",
    line: "bg-wl-red",
    tint: "bg-wl-red-tint",
    body: "Reported traffic crashes within 250 meters of each stop, and the street around each Denver stop: high-injury streets, signals, curb ramps and sidewalk.",
    example: "Which stops have the most crashes nearby?",
    source: "From Denver Open Data crash records and street layers",
  },
  {
    name: "Equity and access",
    line: "bg-wl-navy",
    tint: "bg-wl-navy-tint",
    body: "Where weak service overlaps with neighborhoods that rely on transit, how many jobs each neighborhood reaches by transit, and scooters and e-bikes near each stop.",
    example: "Which high-need stops have the least sidewalk around them?",
    source: "From U.S. Census ACS 2023 and LODES jobs, Colorado EnviroScreen, Denver’s equity index and Veo",
  },
  {
    name: "Alerts and closures",
    line: "bg-wl-red",
    tint: "bg-wl-red-tint",
    body: "Service alerts by route and day, and the stops RTD has closed or detoured, since November 2, 2026.",
    example: "Which stops are closed right now?",
    source: "From RTD GTFS-Realtime service alerts",
  },
  {
    name: "Report cards and ridership",
    line: "bg-wl-teal",
    tint: "bg-wl-teal-tint",
    body: "One row per stop or route summing up the last 28 days, monthly boardings by mode, and RTD’s own on-time figures beside ours.",
    example: "Which routes have the worst report card?",
    source: "From the tables above, the National Transit Database and RTD’s monthly reports",
  },
  {
    name: "Right now",
    line: "bg-wl-ink2",
    tint: "bg-wl-navy-tint",
    body: "Which routes are running and how late buses are, from live vehicle data that trails real time by 15–30 minutes.",
    example: "Which routes are running right now?",
    source: "From RTD GTFS-Realtime, loaded every 15 minutes",
  },
];
