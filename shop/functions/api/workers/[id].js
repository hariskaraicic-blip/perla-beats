// /api/workers/[id] — POST executes a worker
import { json, WORKER_CONFIGS, callNIM, callXAI, callMistral, extractContent } from "../_shared.js";

export async function onRequest(context) {
  const { request, env, params } = context;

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

  // params.id comes from the [id] dynamic route
  const workerId = params?.id || "unknown";

  if (request.method !== "POST") {
    return json({ error: "Use POST to execute a worker. Worker ID: " + workerId }, 405);
  }

  const config = WORKER_CONFIGS[workerId];
  if (!config) return json({ error: "Worker not found", worker: workerId }, 404);

  const data = await request.json().catch(() => ({}));
  const task = data.task || "Pomozi mi sa informacijama.";
  const skill = data.skill || null;
  const max_tokens = data.max_tokens || 400;

  const messages = [
    { role: "system", content: config.system_prompt },
    { role: "user", content: skill ? `[Skill: ${skill}] ${task}` : task },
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
          worker: workerId, worker_name: config.name, model: config.model_name,
          provider: "nim_fallback",
          response: extractContent(j),
          usage: j.usage, timestamp: new Date().toISOString(),
        });
      }
    }

    return json({ error: "Model API error", status: r.status, detail: errText }, 502);
  }

  const j = await r.json();
  return json({
    worker: workerId, worker_name: config.name, model: config.model_name,
    provider: config.provider,
    response: extractContent(j),
    usage: j.usage, timestamp: new Date().toISOString(),
  });
}
