
const ALLOWED_SERIES = new Set([
  "DTWEXBGS",
  "DGS10",
  "DFII10",
  "CPIAUCSL",
  "FEDFUNDS",
  "VIXCLS"
]);

export async function onRequestGet({ request, env }) {
  const params = new URL(request.url).searchParams;

  const id = params.get("id");
  const start = params.get("cosd") || "2020-01-01";
  const end = params.get("coed") || "2026-12-31";

  if (!ALLOWED_SERIES.has(id)) {
    return new Response("Unsupported FRED series", {
      status: 400
    });
  }

  const validDate = /^\d{4}-\d{2}-\d{2}$/;

  if (!validDate.test(start) || !validDate.test(end) || start > end) {
    return new Response("Invalid date range", {
      status: 400
    });
  }

  if (!env.FRED_API_KEY) {
    return new Response("FRED_API_KEY secret is missing", {
      status: 500
    });
  }

  const url = new URL(
    "https://api.stlouisfed.org/fred/series/observations"
  );

  url.searchParams.set("series_id", id);
  url.searchParams.set("api_key", env.FRED_API_KEY);
  url.searchParams.set("file_type", "json");
  url.searchParams.set("observation_start", start);
  url.searchParams.set("observation_end", end);

  try {
    const response = await fetch(url.toString());

    if (!response.ok) {
      console.error("FRED API HTTP error:", response.status);
      return new Response("FRED API request failed", {
        status: 502
      });
    }

    const data = await response.json();

    if (!Array.isArray(data.observations)) {
      console.error("Unexpected FRED response");
      return new Response("Invalid FRED API response", {
        status: 502
      });
    }

    const rows = data.observations
      .filter(o => o.value !== "." && o.value !== "")
      .map(o => `${o.date},${o.value}`);

    const csv = [
      `observation_date,${id}`,
      ...rows
    ].join("\n");

    return new Response(csv, {
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Cache-Control": "public, max-age=3600"
      }
    });

  } catch (error) {
    console.error("FRED connection error:", error.message);

    return new Response("Unable to retrieve FRED observations", {
      status: 502
    });
  }
}
