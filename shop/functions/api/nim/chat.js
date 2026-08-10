// /api/nim/chat — direct NIM chat completions
import { json, NIM, NIM_MODEL, callNIM } from "../_shared.js";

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

  try {
    const data = await request.json();
    const r = await callNIM(env, data.model, data.messages, data.max_tokens || 400, data.temperature || 0.8);

    if (!r.ok) {
      const errText = await r.text();
      return json({
        error: "NIM error",
        status: r.status,
        detail: errText,
        key_length: env.NVIDIA_API_KEY ? env.NVIDIA_API_KEY.length : 0,
        key_prefix: env.NVIDIA_API_KEY ? env.NVIDIA_API_KEY.substring(0, 15) : "undefined",
      }, 502);
    }

    const j = await r.json();
    return json(j);
  } catch (e) {
    return json({
      error: "NIM error",
      detail: String(e),
      key_length: env.NVIDIA_API_KEY ? env.NVIDIA_API_KEY.length : 0,
    }, 502);
  }
}
