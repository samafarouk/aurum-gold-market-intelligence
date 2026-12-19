
const ALLOWED_SERIES = new Set([
  "DTWEXBGS",
  "DGS10",
  "DFII10",
  "CPIAUCSL",
  "FEDFUNDS",
  "VIXCLS"
]);

export async function onRequestGet({ request }) {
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

  const url = new URL(
    "https://fred.stlouisfed.org/graph/fredgraph.csv"
  );

  url.searchParams.set("id", id);
  url.searchParams.set("cosd", start);
  url.searchParams.set("coed", end);

  try {
    const response = await fetch(url.toString());

    if (!response.ok) {
      return new Response(`FRED error: ${response.status}`, {
        status: 502
      });
    }

    const csv = await response.text();

    if (!csv.includes("observation_date")) {
      return new Response("Invalid FRED response", {
        status: 502
      });
    }

    return new Response(csv, {
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Cache-Control": "public, max-age=3600"
      }
    });

  } catch (error) {
    return new Response("Unable to retrieve FRED data", {
      status: 502
    });
  }
}
