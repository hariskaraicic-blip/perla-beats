// /ponuda — AI-powered offer (uses NVIDIA NIM)
import { json, NIM, NIM_MODEL, extractContent } from "./api/_shared.js";

export async function onRequest(context) {
  const { request, env } = context;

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

  const d = {};
  try { Object.assign(d, await request.json()); } catch (_) {}

  if (!env.NVIDIA_API_KEY) return json({ error: "NVIDIA_API_KEY nije konfigurisan" }, 500);

  const r = await fetch(NIM, {
    method: "POST",
    headers: {
      "Authorization": "Bearer " + env.NVIDIA_API_KEY,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model: NIM_MODEL,
      messages: [
        { role: "system", content: "Si prodavac beatova za 'We Do Care Music'. Odgovari na bosanskom, kratko, lepo. Cijene: 15/55/90 KM." },
        { role: "user", content: d.upit || "Želim beat za rep" }
      ],
      max_tokens: 400, temperature: 0.8,
    }),
  });

  const j = await r.json();
  return json({ ponuda: extractContent(j) });
}
