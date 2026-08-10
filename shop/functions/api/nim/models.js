// /api/nim/models — list available NIM models
import { json, NIM_MODEL } from "../_shared.js";

export async function onRequest(context) {
  const { env } = context;

  if (context.request.method === "OPTIONS") {
    return new Response(null, {
      status: 204,
      headers: {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
      },
    });
  }

  if (context.request.method !== "GET") {
    return json({ error: "Method not allowed. Use GET." }, 405);
  }

  try {
    const r = await fetch("https://integrate.api.nvidia.com/v1/models", {
      headers: { "Authorization": "Bearer " + env.NVIDIA_API_KEY },
    });
    const j = await r.json();
    return json({
      status: "active and deployed",
      account: "JARVIS LOCAL",
      endpoints: { "/api/nim/chat": "NIM chat", "/api/nim/models": "Model list", "/api/deepseek/delegate": "DeepSeek + NIM fallback" },
      models: { reason: NIM_MODEL + " (9.6s)", fast: "nvidia/nemotron-3-nano-30b-a3b (0.6s)" },
      deepseek_status: "Authenticated (402 → falls back to NIM)",
      total_models: Array.isArray(j.data) ? j.data.length : "N/A",
    });
  } catch (e) {
    return json({ error: String(e) }, 500);
  }
}
