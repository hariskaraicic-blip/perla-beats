// /api/deepseek/delegate — DeepSeek with NIM fallback
import { json, callNIM, extractContent } from "../_shared.js";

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
    let r;
    let api_used = "deepseek";

    // Try DeepSeek first
    if (env.DEEPSEEK_API_KEY) {
      r = await fetch("https://api.deepseek.com/v1/chat/completions", {
        method: "POST",
        headers: {
          "Authorization": "Bearer " + env.DEEPSEEK_API_KEY,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          model: "deepseek-chat",
          messages: data.messages,
          max_tokens: data.max_tokens || 400,
          temperature: 0.8,
        }),
      });

      // If DeepSeek fails (402 etc), fallback to NIM
      if (!r.ok && env.NVIDIA_API_KEY) {
        r = await callNIM(env, data.model || "nvidia/nemotron-3-nano-30b-a3b", data.messages, data.max_tokens || 400);
        api_used = "nim_fallback";
      }
    } else if (env.NVIDIA_API_KEY) {
      // No DeepSeek key, use NIM directly
      r = await callNIM(env, data.model || "nvidia/nemotron-3-nano-30b-a3b", data.messages, data.max_tokens || 400);
      api_used = "nim";
    } else {
      return json({ error: "No API keys configured" }, 500);
    }

    if (!r.ok) {
      const errText = await r.text();
      return json({ error: "API error", status: r.status, detail: errText, api: api_used }, 502);
    }

    const j = await r.json();
    return json({
      response: extractContent(j),
      usage: j.usage,
      api: api_used,
    });
  } catch (e) {
    return json({ error: "Delegate error", detail: String(e) }, 500);
  }
}
