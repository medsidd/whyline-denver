import type { Metadata } from "next";
import Link from "next/link";
import { LegalPage } from "@/components/landing/LegalPage";
import { pageMetadata } from "@/lib/seo";
import { CENSUS_NOTICE, GITHUB } from "@/lib/links";

export const metadata: Metadata = pageMetadata({
  title: "Data Attribution | WhyLine Denver",
  description: "Sources, licenses and required notices for the data used by WhyLine Denver.",
  path: "/attribution",
});

export default function AttributionPage() {
  return (
    <LegalPage title="Data Attribution" updated="November 28, 2026">
      <p>
        WhyLine Denver combines public data from the organizations below. Each source keeps its own terms, and public
        availability doesn’t mean every dataset can be reused without conditions. Review the linked terms before you
        redistribute data downloaded from WhyLine. None of these organizations endorses WhyLine Denver.
      </p>

      <h2>Regional Transportation District (RTD)</h2>
      <p>
        Schedule (GTFS) and realtime (GTFS-Realtime trip updates and vehicle positions) data are provided by RTD and used
        under the{" "}
        <a href="https://www.rtd-denver.com/open-records/open-spatial-information/gtfs-realtime-license-agreement">
          RTD GTFS-Realtime license agreement
        </a>
        . RTD owns the data and provides it “as is” without warranty. WhyLine Denver is an unofficial website: it is not
        endorsed by, sponsored by or affiliated with RTD, and its views are not RTD’s. RTD’s names, logos and trademarks are
        not used to brand this site. Monthly on-time figures come from RTD’s published operations reports.
      </p>

      <h2>City and County of Denver</h2>
      <p>
        Traffic crash records, the sidewalk inventory and the Department of Transportation and Infrastructure (DOTI)
        equity index come from the{" "}
        <a href="https://opendata-geospatialdenver.hub.arcgis.com/">City and County of Denver Open Data Catalog</a> and are
        used under the terms published with each dataset. Location and reporting quality vary, and a missing sidewalk record
        doesn’t mean there is no sidewalk.
      </p>

      <h2>Colorado Department of Public Health and Environment (CDPHE)</h2>
      <p>
        Environmental burden percentiles and disproportionately impacted community status come from{" "}
        <a href="https://cdphe.colorado.gov/enviroscreen">Colorado EnviroScreen</a> 2.0, published by CDPHE. Percentiles
        rank areas within Colorado and describe places, not people. CDPHE does not endorse this site.
      </p>

      <h2>U.S. Census Bureau</h2>
      <p>
        <strong>{CENSUS_NOTICE}</strong>
      </p>
      <p>
        American Community Survey 2023 five-year estimates and TIGERweb tract boundaries are used under the{" "}
        <a href="https://www.census.gov/data/developers/about/terms-of-service.html">Census Data API terms of service</a>.
        Estimates describe areas, carry sampling uncertainty, and must not be used to identify any person, household or
        business. Jobs by tract come from the Census Bureau’s LEHD Origin-Destination Employment Statistics (LODES).
      </p>

      <h2>Federal Transit Administration</h2>
      <p>
        RTD’s monthly boardings, revenue hours and miles come from the FTA’s{" "}
        <a href="https://www.transit.dot.gov/ntd">National Transit Database</a>, published on{" "}
        <a href="https://data.transportation.gov/">data.transportation.gov</a>. The FTA does not endorse this site.
      </p>

      <h2>Veo</h2>
      <p>
        Scooter and e-bike availability near stops is counted from Veo’s public Denver{" "}
        <a href="https://gbfs.org/">GBFS</a> feed. WhyLine publishes only counts near stops, never vehicle identifiers.
        Veo does not endorse this site.
      </p>

      <h2>NOAA</h2>
      <p>
        Daily weather observations for Denver International Airport (station USW00003017) come from NOAA’s National Centers
        for Environmental Information through the{" "}
        <a href="https://www.ncei.noaa.gov/cdo-web/">Climate Data Online</a> service. NOAA does not endorse this site.
        Days NOAA has not yet published are filled with modeled weather from{" "}
        <a href="https://open-meteo.com/">Open-Meteo</a>, licensed under{" "}
        <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, until NOAA data arrives.
      </p>

      <h2>Software</h2>
      <p>
        WhyLine Denver’s code is released under the MIT License on <a href={GITHUB}>GitHub</a>. It is built with open-source
        software, including Next.js, React, dbt, MapLibre and deck.gl, each under its own license. Dashboard base
        maps are © <a href="https://carto.com/attributions">CARTO</a> and ©{" "}
        <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, credited on the map itself.
        Job-access travel times are routed over OpenStreetMap streets (
        <a href="https://opendatacommons.org/licenses/odbl/">ODbL</a>).
      </p>

      <h2>Report a problem</h2>
      <p>
        If you’re a data provider and believe your data is used incorrectly, or an attribution is missing, please open an
        issue on <a href={`${GITHUB}/issues`}>GitHub</a> and we’ll fix it. See also the{" "}
        <Link href="/terms">Terms of Use</Link>.
      </p>
    </LegalPage>
  );
}
