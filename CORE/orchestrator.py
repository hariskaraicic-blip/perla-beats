#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SWARM - MASTER ORCHESTRATOR (HexHe 1 Chief Executive)
Dijeli zadatke po modelima prema sposobnostima i cijeni.

Sve besplatno / vec placeno (kljucevi u .env)

Architecture (from hermesstru.md):
- Master Orchestrator: Vision translator and resource allocator
- Strategy Directors (3): Product, Growth, Finance
- Execution Workers (50-300): Code, Copy, Design, Analysis, Sales Enablement
- QA Sentinels (8-15): Testing, Optimization, Security, UX, Messaging
- Release Engineers (2-4): CI/CD pipeline, multi-region deployments
"""

import os, sys, json
from datetime import datetime

# Path configuration
HERMES_HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(os.path.abspath(__file__))

# Worker models configuration
WORKERS = {
    "reason": {
        "provider": "nvidia",
        "model": "nvidia/nim-llama-3.3-nemotron-4-340b-reward-8b",
        "role": "Strategic reasoning, complex problem solving",
        "swarm_role": "Strategy Director / QA Sentinel"
    },
    "fast": {
        "provider": "nvidia",
        "model": "nvidia/nim-mistral-7b-instruct",
        "role": "Fast inference, code generation, simple tasks",
        "swarm_role": "Execution Worker (Build/Debug)"
    },
    "creative": {
        "provider": "xai",
        "model": "grok-3-mini",
        "role": "Creative content, copywriting, marketing",
        "swarm_role": "Execution Worker (Copy/Content)"
    },
    "code": {
        "provider": "mistral",
        "model": "mistral-large-latest",
        "role": "Code generation, review, documentation",
        "swarm_role": "Execution Worker (Backend/Frontend)"
    },
    "voice": {
        "provider": "nemo",
        "model": "stt_en_conformer_ctc_small",
        "role": "ASR + TTS (NeMo ASR + edge-tts)",
        "swarm_role": "QA Sentinel (Voice UX)"
    }
}

# Swarm architecture components
SWARM_ARCHITECTURE = {
    "layers": {
        "master_orchestrator": {
            "name": "Master Orchestrator (HexHe 1)",
            "description": "Vision translator and resource allocator",
            "workers": ["reason", "fast", "creative", "code"],
            "responsibilities": [
                "Translate strategic objectives to micro-tasks",
                "Monitor all layers, reallocate resources",
                "Continuous learning and optimization"
            ]
        },
        "strategy_directors": {
            "count": 3,
            "profiles": {
                "product_director": {
                    "worker": "code",
                    "focus": "Product roadmap, feature implementation, user experience",
                    "ci_cd_phase": "New Ideas + Implement & Improve"
                },
                "growth_director": {
                    "worker": "creative",
                    "focus": "Customer acquisition, marketing channels, conversion optimization",
                    "ci_cd_phase": "Live Knowledge + Implement & Improve"
                },
                "finance_director": {
                    "worker": "reason",
                    "focus": "Unit economics, margin tracking, revenue optimization",
                    "ci_cd_phase": "Root Cause Analysis + Live Knowledge"
                }
            }
        },
        "execution_workers": {
            "min_count": 5,
            "max_count": 20,
            "templates": {
                "frontend_engineer": {
                    "worker": "code",
                    "skill": "React/Vue component development",
                    "tools": ["code generation", "component architecture"],
                    "parallel_instances": 5
                },
                "backend_engineer": {
                    "worker": "code",
                    "skill": "API design, database optimization",
                    "tools": ["API development", "server architecture"],
                    "parallel_instances": 4
                },
                "data_analyst": {
                    "worker": "reason",
                    "skill": "Market intelligence, customer behavior analysis",
                    "tools": ["data processing", "competitive analysis"],
                    "parallel_instances": 3
                },
                "copywriter": {
                    "worker": "creative",
                    "skill": "Headlines, sales scripts, email sequences",
                    "tools": ["content generation", "copywriting"],
                    "parallel_instances": 4
                },
                "design_artist": {
                    "worker": "creative",
                    "skill": "Landing pages, wireframes, brand assets",
                    "tools": ["design generation", "UI/UX design"],
                    "parallel_instances": 2
                }
            }
        },
        "qa_sentinels": {
            "count": 6,
            "types": {
                "performance_sentinel": {
                    "worker": "reason",
                    "monitors": ["response_time", "latency", "server_health"],
                    "thresholds": {"max_latency_ms": 200, "max_error_rate": 0.05}
                },
                "conversion_sentinel": {
                    "worker": "fast",
                    "monitors": ["conversion_rate", "ctr", "retention"],
                    "thresholds": {"min_conversion": 0.02, "min_retention_7d": 0.6}
                },
                "security_sentinel": {
                    "worker": "code",
                    "monitors": ["vulnerabilities", "compliance", "data_encryption"],
                    "thresholds": {"max_critical_issues": 0}
                },
                "ux_sentinel": {
                    "worker": "reason",
                    "monitors": ["usability_score", "task_completion", "nps"],
                    "thresholds": {"min_usability": 7.0, "min_nps": 50}
                },
                "messaging_sentinel": {
                    "worker": "creative",
                    "monitors": ["brand_consistency", "clarity", "accuracy"],
                    "thresholds": {"max_confusion_score": 0.3}
                },
                "financial_sentinel": {
                    "worker": "reason",
                    "monitors": ["cac", "ltv", "margin_by_pillar"],
                    "thresholds": {"min_ltv_cac_ratio": 3.0, "min_margin": 0.75}
                }
            }
        },
        "release_engineers": {
            "count": 2,
            "responsibilities": [
                "CI/CD pipeline management",
                "Multi-region deployments",
                "Automated rollback procedures",
                "Post-deployment monitoring"
            ]
        }
    },
    "communication_protocol": {
        "lateral_ai_communication": {
            "description": "How AI agents talk to each other without human intervention",
            "example": "Sales Strategy Agent -> Pricing Agent: 'Healthcare buyers value ROI transparency'",
            "feedback_loop": "Deployment -> Metrics Collection -> Root Cause Analysis -> Hypothesis -> Implementation -> Deployment"
        }
    },
    "quality_gates": {
        "level_1_raw_output": {"threshold": 0.70, "handler": "automated"},
        "level_2_strategy_review": {"threshold": 0.85, "handler": "strategy_director"},
        "level_3_qa_validation": {"threshold": 0.95, "handler": "qa_sentinel"},
        "level_4_final_polish": {"threshold": 0.99, "handler": "human"}
    }
}

def delegate(task, role="fast", **kwargs):
    """Chief Executive dijeli po ulozi"""
    role_map = {
        "reason": "reason",
        "analyze": "reason",
        "fast": "fast",
        "social": "creative",
        "sales": "creative",
        "code": "code",
        "build": "code",
        "voice": "voice",
        "creative": "creative"
    }
    
    worker = role_map.get(role, "fast")
    
    # Import the worker module
    sys.path.insert(0, BASE)
    from nim import worker_pool
    
    result = worker_pool.ask(worker, task, **kwargs)
    return result

def spawn_worker(worker_type, brief, project_name="we_do_care_music"):
    """Spawn a specialized AI worker for a task"""
    
    # Get the appropriate agent template
    executor = None
    
    templates = SWARM_ARCHITECTURE["layers"]["execution_workers"]["templates"]
    
    if worker_type in templates:
        template = templates[worker_type]
        executor = delegate(brief, role=template["worker"])
    elif worker_type in SWARM_ARCHITECTURE["layers"]["qa_sentinels"]["types"]:
        sentinel = SWARM_ARCHITECTURE["layers"]["qa_sentinels"]["types"][worker_type]
        executor = delegate(brief, role=sentinel["worker"])
    else:
        executor = delegate(brief, role="fast")
    
    return executor

def run_ci_cd_cycle(objective, project_name="we_do_care_music"):
    """Execute a full CI/CD cycle with AI Swarm coordination"""
    
    # Import the CI/CD pipeline
    from ci_cd_pipeline import execute_ci_cd_pipeline
    
    # Execute the pipeline
    result = execute_ci_cd_pipeline(objective, project_name)
    
    # Log to knowledge base
    log_path = os.path.join(HERMES_HOME, "KNOWLEDGE_BASE", "ci_cd_runs.json")
    
    run_log = {
        "timestamp": datetime.now().isoformat(),
        "project": project_name,
        "objective": objective,
        "result": result
    }
    
    # Append to log
    try:
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
        if os.path.exists(log_path):
            with open(log_path, "r", encoding="utf-8") as f:
                logs = json.load(f)
        else:
            logs = []
        logs.append(run_log)
        with open(log_path, "w", encoding="utf-8") as f:
            json.dump(logs, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[Master Orchestrator] Warning: Could not log to knowledge base: {e}")
    
    return result

def get_swarm_status():
    """Return current swarm status"""
    return SWARM_ARCHITECTURE

MODELS_TO_DISPLAY = {
    "reason": WORKERS["reason"]["model"],
    "fast": WORKERS["fast"]["model"],
    "creative": WORKERS["creative"]["model"],
    "code": WORKERS["code"]["model"],
    "voice": WORKERS["voice"]["model"],
}

if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "status"

    # CLI režim: python orchestrator.py <role> "<prompt>"
    # role ∈ {reason, fast, creative, code, voice, ask, status}
    ROLE_MAP = {
        "reason":   ("reason", "main"),    # 49B - strategic reasoning
        "analyze":  ("reason", "main"),
        "fast":     ("fast",   "fast"),    # 30B - quick inference
        "social":   ("creative", None),    # xAI grok
        "creative": ("creative", None),
        "code":     ("code",   None),      # Mistral
        "voice":    ("voice",  None),      # NeMo
    }

    if arg in ("status", "help", "-h", "--help"):
        print("=" * 60)
        print("HERMES AI SWARM - MASTER ORCHESTRATOR (HexHe 1)")
        print("=" * 60)
        print(f"Timestamp: {datetime.now().isoformat()}")
        print(f"Version: HexHe 1 (beta)")
        print(f"Architecture Layers: {len(SWARM_ARCHITECTURE['layers'])}")
        print(f"Worker Types: {len(WORKERS)}")
        print(f"Quality Gates: {len(SWARM_ARCHITECTURE['quality_gates'])}")
        print("\nWorker Roles:")
        for role, config in WORKERS.items():
            print(f"  {role:10s} | {config['provider']:8s} | {config['model']}")
        print("\nSwarm Layers:")
        for layer, config in SWARM_ARCHITECTURE["layers"].items():
            if isinstance(config, dict) and "name" in config:
                print(f"  {layer:20s} | {config['name']}")
        print("\n" + "=" * 60)
        if arg == "status":
            print("\nExecuting test CI/CD cycle...")
            result = run_ci_cd_cycle("Initialize HERMES AI Swarm architecture", "system_init")
            print(json.dumps(result, indent=2, default=str))
        sys.exit(0)

    # CLI prompt režim: <role> "<prompt>" ili ask "<prompt>"
    prompt = None
    worker_role = None
    tier = "main"

    if arg in ROLE_MAP and len(sys.argv) > 2:
        worker_role = ROLE_MAP[arg][0]
        if arg in ("reason", "fast", "analyze"):
            tier = ROLE_MAP[arg][1] if ROLE_MAP[arg][1] else tier
        prompt = " ".join(sys.argv[2:])

    if arg == "ask" and len(sys.argv) > 2:
        worker_role = "fast"
        tier = "fast"
        prompt = " ".join(sys.argv[2:])

    if prompt:
        try:
            if worker_role in ("reason", "fast") and worker_role in ("reason", "fast"):
                # NIM direktno
                sys.path.insert(0, BASE)
                from nim import ask as nim_ask
                txt, sec = nim_ask(prompt, tier)
                print(f"[{worker_role} @ {MODELS_TO_DISPLAY.get(worker_role, 'nim')} ~{sec:.1f}s]")
                print(txt)
            else:
                # ostali workeri — delegiraj kroz worker_pool
                sys.path.insert(0, BASE)
                from nim import worker_pool
                result = worker_pool.ask(worker_role, prompt)
                print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"GREŠKA: {type(e).__name__}: {e}", file=sys.stderr)
            sys.exit(1)
    elif arg in ROLE_MAP and len(sys.argv) <= 2:
        print(f"Upotreba: python orchestrator.py <role> \"<prompt>\"")
        print(f"  role: {', '.join(ROLE_MAP.keys())} | ask")
        print(f"  Primjer: python orchestrator.py reason \"Koji je najbolji beat za trap?\")")
        sys.exit(0)
    else:
        print(f"Nepoznata komanda: {arg}")
        print(f"Dostupno: status, help, " + ", ".join(ROLE_MAP.keys()) + ", ask")
        sys.exit(2)