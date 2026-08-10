// /api/local/status — health check for all 3 local services
import { json } from "../_shared.js";

export async function onRequest(context) {
  const results = {};

  // JARVIS (:8765)
  try {
    const r = await fetch("http://127.0.0.1:8765/api/health", { signal: AbortSignal.timeout(5000) });
    results.jarvis = { url: "http://127.0.0.1:8765/api/health", ok: r.ok, status: r.status };
    if (r.ok) { const j = await r.json(); results.jarvis.data = j; }
  } catch (e) {
    results.jarvis = { url: "http://127.0.0.1:8765/api/health", ok: false, error: String(e).substring(0, 100) };
  }

  // Odysseus (:7000) — expects 401 (auth required = up)
  try {
    const r = await fetch("http://127.0.0.1:7000/api/companion/ping", { signal: AbortSignal.timeout(5000) });
    results.odysseus = { url: "http://127.0.0.1:7000/api/companion/ping", ok: true, status: r.status, note: "401 = up, auth required" };
  } catch (e) {
    results.odysseus = { url: "http://127.0.0.1:7000/api/companion/ping", ok: false, error: String(e).substring(0, 100) };
  }

  // Kimi WebBridge (:10086)
  try {
    const r = await fetch("http://127.0.0.1:10086/status", { signal: AbortSignal.timeout(5000) });
    results.kimi = { url: "http://127.0.0.1:10086/status", ok: r.ok, status: r.status };
    if (r.ok) { const j = await r.json(); results.kimi.data = j; }
  } catch (e) {
    results.kimi = { url: "http://127.0.0.1:10086/status", ok: false, error: String(e).substring(0, 100) };
  }

  const allUp = results.jarvis.ok && (results.odysseus.ok) && results.kimi.ok;
  return json({ local_services: results, all_up: allUp, routing_mode: "local-first with cloud fallback" });
}
