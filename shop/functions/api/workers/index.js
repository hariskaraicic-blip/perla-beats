// /api/workers — GET returns roster
import { json, WORKER_CONFIGS } from "../_shared.js";

export async function onRequest(context) {
  const { request } = context;

  if (request.method === "OPTIONS") {
    return new Response(null, {
      status: 204,
      headers: {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
      },
    });
  }

  if (request.method !== "GET") {
    return json({ error: "Use GET for worker roster, POST to /api/workers/worker_XX" }, 405);
  }

  const workerList = Object.entries(WORKER_CONFIGS).map(([id, config]) => ({
    id, name: config.name, provider: config.provider,
    model_name: config.model_name, skills: config.skills,
    local_first: config.local_first || false,
  }));

  return json({
    department: "WE DO CORE! AI Worker Department",
    version: "2.1",
    total_workers: 25,
    providers: { "NVIDIA NIM": 14, "xAI Grok": 6, "Mistral": 5 },
    routing: "local-first → NIM (super-49b) → NIM (nano-30b) → DeepSeek → xAI → Mistral",
    local_routing: "JARVIS (:8765), Odysseus (:7000), Kimi (:10086) — health at /api/local/status",
    fallback: "NIM super-49b returns reasoning_content; extractContent() handles both",
    workers: workerList,
  });
}
