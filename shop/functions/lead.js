// /lead — Lead capture
import { json } from "./api/_shared.js";

export async function onRequest(context) {
  const { request } = context;
  const url = new URL(request.url);

  if (request.method === "OPTIONS") {
    return new Response(null, {
      status: 204,
      headers: {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "POST,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
      },
    });
  }

  if (request.method !== "POST") {
    return json({ error: "Method not allowed. Use POST." }, 405);
  }

  const d = await request.json().catch(() => ({}));
  const lead = { email: d.email || "nepoznato", poruka: d.poruka || "", vrijeme: new Date().toISOString(), kanal: url.hostname };
  console.log("LEAD:", JSON.stringify(lead));
  return json({ ok: true, msg: "Hvala! Javićemo se isti dan." });
}
