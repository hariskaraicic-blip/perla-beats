// /api/local/jarvis/proxy — proxy requests to JARVIS (:8765)
import { json } from "../_shared.js";

export async function onRequest(context) {
  const { request, env } = context;
  const url = new URL(request.url);
  // Extract path after /api/local/jarvis/
  const jp = url.pathname.replace(/^\/api\/local\/jarvis\/?/, "");
  const target = "http://127.0.0.1:8765/" + jp;

  const opts = { method: request.method, headers: { "Content-Type": "application/json" } };
  if (request.method !== "GET" && request.method !== "HEAD") {
    opts.body = await request.text();
  }

  try {
    const r = await fetch(target, { ...opts, signal: AbortSignal.timeout(10000) });
    const data = await r.text();
    let parsed = null;
    try { parsed = JSON.parse(data); } catch (_) { parsed = data; }
    return json({ ok: r.ok, status: r.status, target, data: parsed });
  } catch (e) {
    return json({ ok: false, error: String(e).substring(0, 150), target }, 502);
  }
}
