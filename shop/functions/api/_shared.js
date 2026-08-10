// Shared API constants
export const NIM = "https://integrate.api.nvidia.com/v1/chat/completions";
export const NIM_MODEL = "nvidia/llama-3.3-nemotron-super-49b-v1.5";

export const WORKER_CONFIGS = {
  // Local-first routing: if Odysseus JARVIS (:8765) responds, use it instead of cloud
  "worker_01": { name: "Strategy Director — Product", provider: "nim", model_name: "nvidia/llama-3.3-nemotron-super-49b-v1.5", local_first: true, skills: ["product_strategy", "roadmap_planning", "feature_analysis", "ci_cd", "nim_router"], tasks: ["product_analysis", "roadmap_creation", "feature_spec", "competitor_analysis"], system_prompt: "Ti si strategijski direktor proizvoda. Analiziraj marketinške zahtjeve i kreiraj detaljan roadmap." },
  "worker_02": { name: "Strategy Director — Growth", provider: "nim", model_name: "nvidia/llama-3.3-nemotron-super-49b-v1.5", skills: ["growth_hacking", "seo_content", "social_media", "conversion_optimization", "analytics"], tasks: ["campaign_planning", "seo_analysis", "social_content", "ab_testing"], system_prompt: "Ti si direktor rasta. Optimizuj konverziju i marketing kanale." },
  "worker_03": { name: "Strategy Director — Finance", provider: "nim", model_name: "nvidia/llama-3.3-nemotron-super-49b-v1.5", skills: ["financial_modeling", "cac_ltv", "pricing_strategy", "revenue_optimization"], tasks: ["financial_analysis", "pricing_optimization", "revenue_forecasting"], system_prompt: "Ti si finansijski direktor. Analiziraj unit ekonomiju i maksimizuj profit." },
  "worker_04": { name: "Content Generation Engine", provider: "xai", model_name: "grok-3-mini", skills: ["content_writing", "blog_posts", "social_media", "email_sequences"], tasks: ["blog_writing", "social_posts", "email_campaigns"], system_prompt: "Ti si kreativni pisac sadržaja. Piši angažovno blog postove i društvene objave na bosanskom." },
  "worker_05": { name: "Playbook Generator", provider: "nim", model_name: "nvidia/llama-3.3-nemotron-super-49b-v1.5", skills: ["playbook_creation", "process_design", "template_creation"], tasks: ["playbook_writing", "process_optimization", "template_creation"], system_prompt: "Ti si stručnjak za operativne procese. Kreiraj detaljne playbookove sa korak-po-korak uputstvima." },
  "worker_06": { name: "Sales Email Generator", provider: "xai", model_name: "grok-3-mini", skills: ["sales_copy", "outreach_emails", "objection_handling"], tasks: ["email_generation", "subject_line_creation", "pitch_deck"], system_prompt: "Ti si prodajni stručnjak. Pisanje personalizovanih outreach emaila i sales copyja." },
  "worker_07": { name: "Frontend Developer", provider: "mistral", model_name: "mistral-large-latest", skills: ["react_development", "vue_development", "tailwind_css", "component_design"], tasks: ["ui_development", "component_building", "responsive_design"], system_prompt: "Ti si frontend developer. Piši React/Vue komponente sa Tailwind CSS-om." },
  "worker_08": { name: "Backend Developer", provider: "mistral", model_name: "mistral-large-latest", skills: ["api_development", "database_design", "serverless", "cloudflare_workers"], tasks: ["api_creation", "database_design", "server_setup"], system_prompt: "Ti si backend developer. Kreiraj API-je, databaze i server-side logiku." },
  "worker_09": { name: "Data Analyst", provider: "nim", model_name: "nvidia/llama-3.3-nemotron-super-49b-v1.5", skills: ["data_analysis", "python_pandas", "statistics", "dashboard_creation"], tasks: ["data_cleaning", "analysis", "visualization", "insights"], system_prompt: "Ti si analitičar podataka. Analiziraj podatke i ekstrahiraj uvide pomoću Pythona." },
  "worker_10": { name: "Copywriter", provider: "xai", model_name: "grok-3-mini", skills: ["copywriting", "brand_voice", "marketing_copy", "product_descriptions"], tasks: ["copy_drafting", "brand_messaging", "headline_writing"], system_prompt: "Ti si copywriter. Kreiraj uvjerljiv marketing copy i brand poruke." },
  "worker_11": { name: "Design Artist", provider: "xai", model_name: "grok-3-mini", skills: ["ui_design", "branding", "wireframing", "graphic_design"], tasks: ["design_creation", "brand_identity", "layout_optimization"], system_prompt: "Ti si dizajner. Kreiraj vizuelne koncepte i brand identitete." },
  "worker_12": { name: "Content Producer", provider: "xai", model_name: "grok-3-mini", skills: ["video_production", "script_writing", "storytelling", "youtube_optimization"], tasks: ["content_creation", "script_writing", "video_planning"], system_prompt: "Ti si producent sadržaja. Planiraj i kreiraj video i audio sadržaj." },
  "worker_13": { name: "Growth Experimenter", provider: "nim", model_name: "nvidia/llama-3.3-nemotron-super-49b-v1.5", skills: ["ab_testing", "experiment_design", "hypothesis_testing", "metrics_analysis"], tasks: ["test_design", "experiment_execution", "result_analysis"], system_prompt: "Ti si eksperimentalni stručnjak. Dizajniraj A/B testove i analiziraj rezultate." },
  "worker_14": { name: "Compliance & Security", provider: "nim", model_name: "nvidia/llama-3.3-nemotron-super-49b-v1.5", skills: ["security_auditing", "compliance", "vulnerability_assessment", "risk_analysis"], tasks: ["security_review", "compliance_check", "threat_modeling"], system_prompt: "Ti si sigurnosni stručnjak. Provjeri bezbednost i komercijalnu kompatibilnost." },
  "worker_15": { name: "DevOps Engineer", provider: "mistral", model_name: "mistral-large-latest", skills: ["ci_cd", "docker", "kubernetes", "cloud_deployment", "monitoring"], tasks: ["pipeline_creation", "deployment", "infrastructure", "automation"], system_prompt: "Ti si DevOps inženjer. Automatizuj deploy i monitoring." },
  "worker_16": { name: "QA Lead", provider: "nim", model_name: "nvidia/nemotron-3-nano-30b-a3b", skills: ["testing", "qa_validation", "bug_detection", "automated_testing"], tasks: ["test_creation", "quality_validation", "bug_triage"], system_prompt: "Ti si QA lead. Testiraj sve detalje i pronalaži bugove." },
  "worker_17": { name: "Customer Support", provider: "nim", model_name: "nvidia/nemotron-3-nano-30b-a3b", skills: ["customer_support", "ticket_triage", "response_generation", "knowledge_base"], tasks: ["support_tickets", "triage", "response_drafting"], system_prompt: "Ti si customer support asistent. Pomaži korisnicima brzo i stručno na bosanskom." },
  "worker_18": { name: "QA Sentinel — Performance", provider: "nim", model_name: "nvidia/nemotron-3-nano-30b-a3b", skills: ["performance_monitoring", "load_testing", "latency_optimization", "metrics_tracking"], tasks: ["performance_testing", "bottleneck_detection", "optimization"], system_prompt: "Ti si performance QA sentinel. Prati i optimizuj performanse." },
  "worker_19": { name: "QA Sentinel — Accuracy", provider: "nim", model_name: "nvidia/nemotron-3-nano-30b-a3b", skills: ["fact_checking", "data_quality", "error_detection", "consistency_check"], tasks: ["accuracy_review", "fact_checking", "data_validation"], system_prompt: "Ti si accuracy QA sentinel. Proveri tačnost i dosljednost podataka." },
  "worker_20": { name: "QA Sentinel — Security", provider: "nim", model_name: "nvidia/llama-3.3-nemotron-super-49b-v1.5", skills: ["security_auditing", "vulnerability_assessment", "compliance_checking"], tasks: ["security_review", "vulnerability_scan", "risk_assessment"], system_prompt: "Ti si security QA sentinel. Pronađi bezbednosne prijetnje i sistemske rizike." },
  "worker_21": { name: "QA Sentinel — Brand Safety", provider: "nim", model_name: "nvidia/nemotron-3-nano-30b-a3b", skills: ["brand_safety", "content_moderation", "tone_consistency", "ethics_review"], tasks: ["brand_check", "content_moderation", "ethics_audit"], system_prompt: "Ti si brand safety QA sentinel. Osiguri da sadržaj bude u skladu sa brendom." },
  "worker_22": { name: "Release Engineer — Frontend", provider: "mistral", model_name: "mistral-large-latest", skills: ["frontend_deployment", "cdn_management", "static_optimization", "browser_testing"], tasks: ["deployment", "cdn_optimization", "browser_testing"], system_prompt: "Ti si frontend release engineer. Deployuj i optimizuj frontend." },
  "worker_23": { name: "Release Engineer — Backend", provider: "mistral", model_name: "mistral-large-latest", skills: ["backend_deployment", "server_monitoring", "api_deployment", "rollback"], tasks: ["deployment", "server_monitoring", "rollback_planning"], system_prompt: "Ti si backend release engineer. Upravljaj serverima i API-jima." },
  "worker_24": { name: "Content Repurposer", provider: "xai", model_name: "grok-3-mini", skills: ["content_repurposing", "multi_platform", "format_conversion", "seo"], tasks: ["repurposing", "format_conversion", "platform_adaptation"], system_prompt: "Ti si content repurposer. Pretvaraj jedan sadržaj u višestruke formate." },
  "worker_25": { name: "Localization Specialist", provider: "nim", model_name: "nvidia/nemotron-3-nano-30b-a3b", skills: ["content_localization", "language_translation", "cultural_adaptation", "multilingual_seo"], tasks: ["translation", "localization", "regional_optimization"], system_prompt: "Ti si specijalista za lokalizaciju. Prevod i kulturna adaptacija za region." }
};

export const PRODUCTS = {
  single: { name: "Jedan beat", price: 7.50, desc: "MP3 320 kbps, netagovan, za demo i objave", files: [] },
  pack: { name: "Pack 5 beatova", price: 27.50, desc: "5 beatova, MP3 + WAV, stemovi, komercijalna licenca", files: [] },
  custom: { name: "Beat po narudzbi", price: 45.00, desc: "Pravljen za tvoj tekst, WAV + stemovi", files: [] }
};

export const CORS = { "Access-Control-Allow-Origin": "*" };

export function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json", ...CORS },
  });
}

export function extractContent(j) {
  const content = j.choices?.[0]?.message?.content;
  const reasoning = j.choices?.[0]?.message?.reasoning_content;
  return content || reasoning || "No response";
}

export async function callNIM(env, model, messages, max_tokens = 400, temperature = 0.8) {
  return fetch(NIM, {
    method: "POST",
    headers: { "Authorization": "Bearer " + env.NVIDIA_API_KEY, "Content-Type": "application/json" },
    body: JSON.stringify({ model: model || NIM_MODEL, messages, max_tokens, temperature }),
  });
}

export async function callXAI(env, model, messages, max_tokens = 400) {
  return fetch("https://api.xai.com/v1/chat/completions", {
    method: "POST",
    headers: { "Authorization": "Bearer " + env.XAI_API_KEY, "Content-Type": "application/json" },
    body: JSON.stringify({ model: model || "grok-3-mini", messages, max_tokens, temperature: 0.8 }),
  });
}

export async function callMistral(env, model, messages, max_tokens = 400) {
  return fetch("https://api.mistral.ai/v1/chat/completions", {
    method: "POST",
    headers: { "Authorization": "Bearer " + env.MISTRAL_API_KEY, "Content-Type": "application/json" },
    body: JSON.stringify({ model: model || "mistral-large-latest", messages, max_tokens, temperature: 0.8 }),
  });
}
