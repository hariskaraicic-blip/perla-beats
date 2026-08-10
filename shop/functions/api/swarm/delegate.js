// /api/swarm/delegate — AI Swarm task routing
import { json, WORKER_CONFIGS, callNIM, callXAI, callMistral, extractContent } from "../_shared.js";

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
    const workerId = data.worker || "worker_01";
    const config = WORKER_CONFIGS[workerId];

    if (!config) {
      return json({ error: "Worker not found", worker: workerId }, 404);
    }

    const task = data.task || "Pomozi mi sa informacijama.";
    const max_tokens = data.max_tokens || 400;

    const messages = [
      { role: "system", content: config.system_prompt },
      { role: "user", content: task },
    ];

    let r;
    if (config.provider === "nim") {
      r = await callNIM(env, config.model_name, messages, max_tokens);
    } else if (config.provider === "xai") {
      r = await callXAI(env, config.model_name, messages, max_tokens);
    } else if (config.provider === "mistral") {
      r = await callMistral(env, config.model_name, messages, max_tokens);
    } else {
      r = await callNIM(env, config.model_name, messages, max_tokens);
    }

    if (!r.ok) {
      const errText = await r.text();

      // Fallback to NIM
      if (config.provider !== "nim" && env.NVIDIA_API_KEY) {
        r = await callNIM(env, config.model_name, messages, max_tokens);
        if (r.ok) {
          const j = await r.json();
          return json({
            worker: workerId, worker_name: config.name, provider: "nim_fallback",
            response: extractContent(j),
            usage: j.usage, timestamp: new Date().toISOString(),
          });
        }
      }

      return json({ error: "Model API error", status: r.status, detail: errText }, 502);
    }

    const j = await r.json();
    return json({
      worker: workerId, worker_name: config.name, provider: config.provider,
      response: j.choices?.[0]?.message?.content || "No response",
      usage: j.usage, timestamp: new Date().toISOString(),
    });
  } catch (e) {
    return json({ error: "Swarm error", detail: String(e) }, 500);
  }
}
