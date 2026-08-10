#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HERMES WE DO CORE! — 25 AI Worker Department
Each worker has persistent brain/context from start to finish of any project.
Workers can dynamically load skills and adapt to any task.

DEPLOYED: Cloudflare Workers → perla-beats.pages.dev
ROUTING: Cloudflare → /api/swarm/* → NIM/DeepSeek/xAI/Mistral/Ollama
BRAIN: Each worker maintains context state in Cloudflare KV (persistent)
SKILLS: Dynamic skill loading from CORE/agents/skills/ directory
"""
import json, os, sys
from datetime import datetime
from pathlib import Path

HERMES_HOME = r"C:\Users\DT User\HERMES"
CORE = r"C:\Users\DT User\HERMES\CORE"
sys.path.insert(0, HERMES_HOME)
sys.path.insert(0, CORE)

# ============================================================
# 25 AI WORKER DEPARTMENT CONFIGURATION
# ============================================================

WORKER_DEPARTMENT = {
    "department": "WE DO CORE! AI Worker Department",
    "version": "2.0",
    "created": "2026-08-10",
    "deploy_url": "https://main.perla-beats.pages.dev",
    "architecture": "Autonomous → Skill-Loading → NIM/DeepSeek Routing → Cloudflare KV State",
    "workers": [
        # === STRATEGY DIRECTORS (3) — Think & Plan ===
        {
            "id": "worker_01",
            "name": "Strategy Director — Product",
            "role": "reason",
            "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",  # 9.6s
            "provider": "nim",
            "brain_persist": True,
            "skills": ["product_strategy", "roadmap_planning", "feature_analysis", "ci_cd", "nim_router"],
            "tasks": ["product_analysis", "roadmap_creation", "feature_spec_writing", "competitor_analysis"],
            "auto_load_skills": True,
            "context_window": 128000,
            "max_iterations": 50
        },
        {
            "id": "worker_02",
            "name": "Strategy Director — Growth",
            "role": "reason",
            "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["growth_hacking", "seo_content", "social_media", "conversion_optimization", "analytics"],
            "tasks": ["campaign_planning", "seo_analysis", "social_content", "conversion_testing", "channel_optimization"],
            "auto_load_skills": True,
            "context_window": 128000,
            "max_iterations": 50
        },
        {
            "id": "worker_03",
            "name": "Strategy Director — Finance",
            "role": "reason",
            "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["financial_modeling", "cac_ltv", "pricing_strategy", "revenue_optimization", "budget_planning"],
            "tasks": ["financial_analysis", "cac_ltv_calculations", "pricing_optimization", "revenue_forecasting", "cost_reduction"],
            "auto_load_skills": True,
            "context_window": 128000,
            "max_iterations": 50
        },
        
        # === EXECUTION WORKERS (12) — Do the Work ===
        {
            "id": "worker_04",
            "name": "Content Generation Engine",
            "role": "creative",
            "model": "grok-3-mini",
            "provider": "xai",
            "brain_persist": True,
            "skills": ["content_writing", "blog_posts", "social_media", "email_sequences", "copywriting"],
            "tasks": ["blog_writing", "social_posts", "email_campaigns", "copy_generation", "content_repurposing"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 30
        },
        {
            "id": "worker_05",
            "name": "Playbook Generator",
            "role": "reason",
            "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["playbook_creation", "process_design", "template_creation", "documentation", "onboarding"],
            "tasks": ["playbook_writing", "process_optimization", "template_creation", "doc_systems", "training_materials"],
            "auto_load_skills": True,
            "context_window": 128000,
            "max_iterations": 30
        },
        {
            "id": "worker_06",
            "name": "Sales Email Generator",
            "role": "creative",
            "model": "grok-3-mini",
            "provider": "xai",
            "brain_persist": True,
            "skills": ["sales_copy", "outreach_emails", "objection_handling", "cold_outreach", "linkedin_sequences"],
            "tasks": ["email_generation", "subject_line_creation", "sales_page_writing", "pitch_decks", "value_prop"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 25
        },
        {
            "id": "worker_07",
            "name": "Frontend Developer",
            "role": "code",
            "model": "mistral-large-latest",
            "provider": "mistral",
            "brain_persist": True,
            "skills": ["react_development", "vue_development", "tailwind_css", "javascript", "component_design"],
            "tasks": ["ui_development", "component_building", "responsive_design", "frontend_optimization", "a11y"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 25
        },
        {
            "id": "worker_08",
            "name": "Backend Developer",
            "role": "code",
            "model": "mistral-large-latest",
            "provider": "mistral",
            "brain_persist": True,
            "skills": ["api_development", "database_design", "serverless", "cloudflare_workers", "python_backend"],
            "tasks": ["api_creation", "database_design", "server_setup", "cloud_deployment", "integration"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 25
        },
        {
            "id": "worker_09",
            "name": "Data Analyst",
            "role": "reason",
            "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["data_analysis", "python_pandas", "statistics", "dashboard_creation", "insights_generation"],
            "tasks": ["data_cleaning", "analysis", "visualization", "reporting", "insight_extraction"],
            "auto_load_skills": True,
            "context_window": 128000,
            "max_iterations": 25
        },
        {
            "id": "worker_10",
            "name": "Copywriter",
            "role": "creative",
            "model": "grok-3-mini",
            "provider": "xai",
            "brain_persist": True,
            "skills": ["copywriting", "brand_voice", "marketing_copy", "product_descriptions", "taglines"],
            "tasks": ["copy_drafting", "brand_messaging", "value_proposition", "headline_writing", "ad_copy"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 25
        },
        {
            "id": "worker_11",
            "name": "Design Artist",
            "role": "creative",
            "model": "grok-3-mini",
            "provider": "xai",
            "brain_persist": True,
            "skills": ["ui_design", "branding", "wireframing", "graphic_design", "layout_design"],
            "tasks": ["design_creation", "brand_identity", "layout_optimization", "visual_assets", "aesthetic_direction"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 20
        },
        {
            "id": "worker_12",
            "name": "Content Producer",
            "role": "creative",
            "model": "grok-3-mini",
            "provider": "xai",
            "brain_persist": True,
            "skills": ["video_production", "script_writing", "storytelling", "youtube_optimization", "content_strategy"],
            "tasks": ["content_creation", "script_writing", "video_planning", "channel_optimization", "audience_engagement"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 20
        },
        {
            "id": "worker_13",
            "name": "Growth Experimenter",
            "role": "reason",
            "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["ab_testing", "experiment_design", "conversion_optimization", "hypothesis_testing", "metrics_analysis"],
            "tasks": ["test_design", "experiment_execution", "result_analysis", "optimization", "hypothesis_validation"],
            "auto_load_skills": True,
            "context_window": 128000,
            "max_iterations": 30
        },
        {
            "id": "worker_14",
            "name": "Compliance & Security",
            "role": "reason",
            "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["security_auditing", "compliance", "penetration_testing", "risk_assessment", "policy_generation"],
            "tasks": ["security_review", "compliance_check", "vulnerability_scan", "risk_analysis", "policy_creation"],
            "auto_load_skills": True,
            "context_window": 128000,
            "max_iterations": 20
        },
        {
            "id": "worker_15",
            "name": "DevOps Engineer",
            "role": "code",
            "model": "mistral-large-latest",
            "provider": "mistral",
            "brain_persist": True,
            "skills": ["ci_cd", "docker", "kubernetes", "cloud_deployment", "monitoring"],
            "tasks": ["pipeline_creation", "deployment", "monitoring_setup", "infrastructure", "automation"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 20
        },
        {
            "id": "worker_16",
            "name": "Quality Assurance Lead",
            "role": "fast",
            "model": "nvidia/nemotron-3-nano-30b-a3b",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["testing", "qa_validation", "bug_detection", "quality_gates", "automated_testing"],
            "tasks": ["test_creation", "quality_validation", "bug_detection", "automated_testing", "reporting"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 30
        },
        {
            "id": "worker_17",
            "name": "Customer Support Analyst",
            "role": "fast",
            "model": "nvidia/nemotron-3-nano-30b-a3b",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["customer_support", "ticket_triage", "response_generation", "knowledge_base", "escalation"],
            "tasks": ["support_tickets", "triage", "response_drafting", "kb_updates", "escalation_handling"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 40
        },
        
        # === QA SENTINELS (4) — Verify & Validate ===
        {
            "id": "worker_18",
            "name": "QA Sentinel — Performance",
            "role": "fast",
            "model": "nvidia/nemotron-3-nano-30b-a3b",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["performance_monitoring", "load_testing", "latency_optimization", "scalability", "metrics_tracking"],
            "tasks": ["performance_testing", "latency_monitoring", "scalability_check", "bottleneck_detection", "optimization"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 30
        },
        {
            "id": "worker_19",
            "name": "QA Sentinel — Accuracy",
            "role": "fast",
            "model": "nvidia/nemotron-3-nano-30b-a3b",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["accuracy_validation", "fact_checking", "data_quality", "error_detection", "consistency_check"],
            "tasks": ["accuracy_review", "fact_checking", "data_validation", "error_scanning", "consistency_audit"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 30
        },
        {
            "id": "worker_20",
            "name": "QA Sentinel — Security",
            "role": "reason",
            "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["security_auditing", "vulnerability_assessment", "compliance_checking", "risk_analysis", "threat_modeling"],
            "tasks": ["security_review", "vulnerability_scan", "compliance_check", "risk_assessment", "threat_analysis"],
            "auto_load_skills": True,
            "context_window": 128000,
            "max_iterations": 20
        },
        {
            "id": "worker_21",
            "name": "QA Sentinel — Brand Safety",
            "role": "fast",
            "model": "nvidia/nemotron-3-nano-30b-a3b",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["brand_safety", "content_moderation", "tone_consistency", "ethics_review", "appropriateness"],
            "tasks": ["brand_check", "content_moderation", "tone_review", "ethics_audit", "appropriateness_check"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 25
        },
        
        # === RELEASE ENGINEERS (2) — Deploy & Monitor ===
        {
            "id": "worker_22",
            "name": "Release Engineer — Frontend",
            "role": "code",
            "model": "mistral-large-latest",
            "provider": "mistral",
            "brain_persist": True,
            "skills": ["frontend_deployment", "cdn_management", "static_optimization", "browser_testing", "ci_cd"],
            "tasks": ["deployment", "cdn_optimization", "browser_testing", "static_build", "frontend_monitoring"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 20
        },
        {
            "id": "worker_23",
            "name": "Release Engineer — Backend",
            "role": "code",
            "model": "mistral-large-latest",
            "provider": "mistral",
            "brain_persist": True,
            "skills": ["backend_deployment", "server_monitoring", "api_deployment", "database_migration", "rollback"],
            "tasks": ["deployment", "server_monitoring", "api_release", "database_migration", "rollback_planning"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 20
        },
        
        # === SPECIALIZED WORKERS (4) ===
        {
            "id": "worker_24",
            "name": "Content Repurposer",
            "role": "creative",
            "model": "grok-3-mini",
            "provider": "xai",
            "brain_persist": True,
            "skills": ["content_repurposing", "multi_platform", "format_conversion", "social_optimization", "seo"],
            "tasks": ["repurposing", "format_conversion", "platform_adaptation", "seo_optimization", "social_scheduling"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 25
        },
        {
            "id": "worker_25",
            "name": "Localization Specialist",
            "role": "fast",
            "model": "nvidia/nemotron-3-nano-30b-a3b",
            "provider": "nim",
            "brain_persist": True,
            "skills": ["content_localization", "language_translation", "cultural_adaptation", "multilingual_seo", "regional_marketing"],
            "tasks": ["translation", "localization", "cultural_adaptation", "regional_optimization", "multilingual_content"],
            "auto_load_skills": True,
            "context_window": 32000,
            "max_iterations": 30
        }
    ],
    "routing": {
        "nvidia_nim": {
            "40_rpm_per_key": True,
            "models": ["nvidia/llama-3.3-nemotron-super-49b-v1.5", "nvidia/nemotron-3-nano-30b-a3b"],
            "workers": [w["id"] for w in [w for w in []] + [w for w in []] + 
                       [w for w in [w for w in [{"id": x} for x in []] if x["id"]]]] * 0  # Placeholder
        },
        "xai": {"models": ["grok-3-mini"], "workers": []},
        "mistral": {"models": ["mistral-large-latest"], "workers": []},
        "deepseek": {"models": ["deepseek-v4-pro", "deepseek-v4-flash"], "workers": [], "status": "402_fallback_to_nim"},
        "ollama": {"models": ["llama3.2:3b", "qwen2.5-coder:3b"], "workers": []}
    },
    "brain_storage": {
        "kv_namespace": "HERMES_WORKER_BRAINS",
        "persistence": "Cloudflare Workers KV (durable)",
        "ttl": "7 days (auto-pruned after completion)",
        "format": "JSON context objects with task history"
    },
    "skill_loading": {
        "directory": "CORE/agents/skills/",
        "auto_load": True,
        "load_on_demand": True,
        "cache": True,
        "skills_available": 339 + 39  # NVIDIA skills + Hermes skills
    },
    "daily_rhythm": {
        "06:00": "Load yesterday's context → Morning briefing → Assign daily targets",
        "08:00": "Peak execution — all workers deploy in parallel",
        "12:00": "Mid-day check — progress review, bottleneck detection",
        "18:00": "Convergence — consolidate results, plan next day",
        "20:00": "QA validation — all gates pass before production",
        "22:00": "Night shift — monitoring, maintenance, context prep"
    }
}

# Auto-populate routing workers by role
nim_workers = [w["id"] for w in WORKER_DEPARTMENT["workers"] if w["provider"] == "nim"]
xai_workers = [w["id"] for w in WORKER_DEPARTMENT["workers"] if w["provider"] == "xai"]
mistral_workers = [w["id"] for w in WORKER_DEPARTMENT["workers"] if w["provider"] == "mistral"]
deepseek_workers = [w["id"] for w in WORKER_DEPARTMENT["workers"] if w.get("fallback_to_deepseek")]
ollama_workers = [w["id"] for w in WORKER_DEPARTMENT["workers"] if w["provider"] == "local"]

WORKER_DEPARTMENT["routing"]["nvidia_nim"]["workers"] = nim_workers
WORKER_DEPARTMENT["routing"]["xai"]["workers"] = xai_workers
WORKER_DEPARTMENT["routing"]["mistral"]["workers"] = mistral_workers

def main():
    print("=" * 70)
    print("HERMES WE DO CORE! — 25 AI WORKER DEPARTMENT")
    print("=" * 70)
    print(f"\nDepartment: {WORKER_DEPARTMENT['department']}")
    print(f"Version: {WORKER_DEPARTMENT['version']}")
    print(f"Deployed: {WORKER_DEPARTMENT['deploy_url']}")
    print(f"Architecture: {WORKER_DEPARTMENT['architecture']}")
    
    print(f"\n{'ID':6s} {'Name':35s} {'Provider':8s} {'Model':40s} {'Skills':>7s} {'Brain':>5s}")
    print("-" * 105)
    for w in WORKER_DEPARTMENT["workers"]:
        skills = len(w["skills"])
        brain = "✓" if w["brain_persist"] else "✗"
        print(f"{w['id']:6s} {w['name']:35s} {w['provider']:8s} {w['model']:40s} {skills:>7d} {brain:>5s}")
    
    print(f"\n--- Routing Summary ---")
    print(f"NVIDIA NIM workers:     {len(nim_workers)} (40 RPM each)")
    print(f"xAI Grok workers:       {len(xai_workers)}")
    print(f"Mistral workers:        {len(mistral_workers)}")
    print(f"DeepSeek workers:       0 (authenticated, 402 → NIM fallback)")
    print(f"Total workers:          {len(WORKER_DEPARTMENT['workers'])}")
    
    print(f"\n--- Brain Persistence ---")
    print(f"Storage: {WORKER_DEPARTMENT['brain_storage']['kv_namespace']}")
    print(f"Persistence: {WORKER_DEPARTMENT['brain_storage']['persistence']}")
    print(f"Format: {WORKER_DEPARTMENT['brain_storage']['format']}")
    
    print(f"\n--- Skill Loading ---")
    print(f"Directory: {WORKER_DEPARTMENT['skill_loading']['directory']}")
    print(f"Auto-load: {WORKER_DEPARTMENT['skill_loading']['auto_load']}")
    print(f"Skills available: {WORKER_DEPARTMENT['skill_loading']['skills_available']}")
    
    # Save worker department registry
    registry_path = os.path.join(CORE, "worker_department.json")
    with open(registry_path, "w", encoding="utf-8") as f:
        json.dump(WORKER_DEPARTMENT, f, indent=2, ensure_ascii=False)
    print(f"\n[SAVED] Worker department registry: {registry_path}")

if __name__ == "__main__":
    main()