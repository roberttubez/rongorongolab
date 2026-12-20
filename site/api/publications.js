// Keep a single read-only query behind the site cache. Previews use their own local catalog.
module.exports = async (req, res) => {
  if (req.method !== "GET") return res.status(405).end();
  const { SUPABASE_URL: base, SUPABASE_PUBLISHABLE_KEY: key } = process.env;
  if (!base || !key?.startsWith("sb_publishable_")) return res.status(503).end();
  try {
    const url = new URL("/rest/v1/research_publications", base);
    url.searchParams.set("select", "author,title,summary,revision,report,repeat_run,review");
    url.searchParams.set("order", "position.asc");
    const response = await fetch(url, {
      headers: { apikey: key }, signal: AbortSignal.timeout(4000), redirect: "error"
    });
    if (response.ok) {
      const rows = await response.json();
      if (Array.isArray(rows) && rows.length) {
        res.setHeader("Cache-Control", "public, max-age=60, s-maxage=300");
        return res.status(200).json(rows);
      }
    }
  } catch {
    // The static snapshot remains available even when the data service is offline.
  }
  return res.status(503).end();
};
