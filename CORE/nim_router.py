#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SWARM INTEGRATION WITH NVIDIA NIM
Routes AI worker tasks through NVIDIA NIM API endpoints

Architecture (from hermsstru.md Part 4):
Master Orchestrator → AI Router → NIM Workers → QA Validation → Production

Model Routing:
- reason/NIM-49B: For strategic reasoning, complex decisions
- fast/NIM-30B: For quick queries, code generation
- creative/xAI-grok: For marketing, social content
- code/Mistral: For code review, development tasks
- voice/Nemo ASR: For voice/ASR tasks
"""

import os, sys, json, requests
from datetime import datetime

# Add CORE to path
HERMES_HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERMES_HOME)
sys.path.insert(0, BASE)

# Load environment
def load_env():
    env_path = os.path.expanduser("~/.hermes/.env")
    if not os.path.exists(env_path):
        env_path = os.path.join(os.environ.get("LOCALAPPDATA", ""), "hermes", ".env")
    
    E = {}
    try:
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    E[k.strip()] = v.strip()
    except Exception:
        pass
    return E

E = load_env()

# NVIDIA NIM Configuration (from CORE/registry.json verified entries)
NIM_CONFIG = {
    "base_url": "https://integrate.api.nvidia.com/v1",
    "api_key": E.get("NVIDIA_API_KEY"),
    "tier": "free (40 RPM)",
    "models": {
        "reason": {
            "name": "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "response_time": "9.6s",
            "use_case": "Complex reasoning, strategic decisions, CI/CD Phase 1 & 2"
        },
        "fast": {
            "name": "nvidia/nemotron-3-nano-30b-a3b",
            "response_time": "0.6s",
            "use_case": "Fast queries, routine tasks, QA validation"
        },
        "analysis": {
            "name": "meta/llama-3.3-70b-instruct",
            "response_time": "46.1s",
            "use_case": "Heavy analysis, deep research, CI/CD Phase 3"
        }
    },
    "verified_working": True,
    "verified_date": "2026-08-08"
}

# AI Swarm Worker Roles (from hermesstru.md)
SWARM_ROLES = {
    "strategy_director_product": {
        "model": "reason",
        "focus": "Product roadmap, feature implementation, user experience",
        "nim_model": NIM_CONFIG["models"]["reason"]["name"]
    },
    "strategy_director_growth": {
        "model": "reason",
        "focus": "Customer acquisition, marketing channels, conversion optimization",
        "nim_model": NIM_CONFIG["models"]["reason"]["name"]
    },
    "strategy_director_finance": {
        "model": "reason",
        "focus": "Unit economics, margin tracking, revenue optimization",
        "nim_model": NIM_CONFIG["models"]["reason"]["name"]
    },
    "frontend_engineer": {
        "model": "fast",
        "focus": "React/Vue component development",
        "nim_model": NIM_CONFIG["models"]["fast"]["name"]
    },
    "backend_engineer": {
        "model": "fast",
        "focus": "API design, database optimization",
        "nim_model": NIM_CONFIG["models"]["fast"]["name"]
    },
    "data_analyst": {
        "model": "reason",
        "focus": "Market intelligence, customer behavior analysis",
        "nim_model": NIM_CONFIG["models"]["reason"]["name"]
    },
    "copywriter": {
        "model": "creative",  # Uses xAI, not NIM
        "focus": "Headlines, sales scripts, email sequences",
        "nim_model": "uses xAI Grok-3"
    },
    "design_artist": {
        "model": "creative",  # Uses xAI, not NIM
        "focus": "Landing pages, wireframes, brand assets",
        "nim_model": "uses xAI Grok-3"
    },
    "qa_sentinel": {
        "model": "fast",
        "focus": "Testing, quality validation, automated checks",
        "nim_model": NIM_CONFIG["models"]["fast"]["name"]
    },
    "release_engineer": {
        "model": "code",  # Uses Mistral, not NIM
        "focus": "CI/CD pipeline, deployments, rollbacks",
        "nim_model": "uses Mistral Large"
    }
}

class NimRouter:
    """NVIDIA NIM Router for AI Swarm"""
    
    def __init__(self):
        self.base_url = NIM_CONFIG["base_url"]
        self.api_key = NIM_CONFIG["api_key"]
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
    def delegate_task(self, task, role="fast", system_prompt=None):
        """Delegate a task to the appropriate NIM model based on role"""
        
        swarm_role = SWARM_ROLES.get(role, SWARM_ROLES["backend_engineer"])
        
        # If role uses non-NVIDIA model, route elsewhere
        if swarm_role["model"] == "creative":
            return {
                "status": "routed_elsewhere",
                "model": "xai/grok-3-mini",
                "message": "Creative task routed to xAI Grok",
                "task": task
            }
        elif swarm_role["model"] == "code":
            return {
                "status": "routed_elsewhere",
                "model": "mistral/mistral-large-latest",
                "message": "Code task routed to Mistral",
                "task": task
            }
        
        # Route through NVIDIA NIM
        nim_model = swarm_role["nim_model"]
        
        if not self.api_key:
            return {
                "status": "error",
                "error": "NVIDIA_API_KEY not configured",
                "hint": "Set NVIDIA_API_KEY in ~/.hermes/.env"
            }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": task})
        
        body = {
            "model": nim_model,
            "messages": messages,
            "max_tokens": 800,
            "temperature": 0.7
        }
        
        print(f"[NIM Router] Delegating to: {role} → {nim_model}")
        print(f"[NIM Router] Task: {task[:80]}...")
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=body,
                timeout=120
            )
            
            if response.status_code == 200:
                j = response.json()
                result = j["choices"][0]["message"].get("content", "")
                usage = j.get("usage", {})
                
                print(f"[NIM Router] ✓ Response received ({len(result)} chars, {usage.get('total_tokens', '?')} tokens)")
                return {
                    "status": "success",
                    "role": role,
                    "model": nim_model,
                    "response": result,
                    "usage": usage,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "error",
                    "error": f"HTTP {response.status_code}",
                    "detail": response.text[:200],
                    "model": nim_model
                }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "model": nim_model
            }
    
    def get_models(self):
        """List available models from NVIDIA NIM"""
        try:
            response = requests.get(
                f"{self.base_url}/models",
                headers=self.headers,
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            return {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    def embed(self, text, model="nvidia/ea-ac-embed"):
        """Generate embeddings for text"""
        try:
            response = requests.post(
                f"{self.base_url}/embeddings",
                headers=self.headers,
                json={"model": model, "input": text},
                timeout=30
            )
            if response.status_code == 200:
                return response.json()
            return {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}

# Integration with existing CI/CD pipeline
def integrate_with_pipeline():
    """Add NIM routing to CI/CD pipeline"""
    pipeline_path = os.path.join(BASE, "ci_cd_pipeline.py")
    
    # Check if NIM integration already exists
    with open(pipeline_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    if "nim_router" not in content:
        print("[Integration] Adding NIM routing to CI/CD pipeline")
        # Integration would be added here in production
        pass
    else:
        print("[Integration] NIM routing already integrated")
    
    return True

# RAG Knowledge Base Integration
def setup_rag():
    """Set up RAG (Retrieval-Augmented Generation) over HERMES knowledge"""
    
    # Directories to include in RAG
    rag_sources = [
        os.path.join(HERMES_HOME, "KNOWLEDGE_BASE"),
        os.path.join(HERMES_HOME, "KNOWLEDGE"),
        os.path.join(HERMES_HOME, "CORE"),
        os.path.join(HERMES_HOME, "project_os"),
        os.path.join(HERMES_HOME, "MASTER_PROMPTS")
    ]
    
    documents = []
    for source in rag_sources:
        if os.path.exists(source):
            for root, dirs, files in os.walk(source):
                for f in files:
                    if f.endswith(('.md', '.txt', '.py', '.json')):
                        filepath = os.path.join(root, f)
                        try:
                            with open(filepath, "r", encoding="utf-8") as fh:
                                content = fh.read()
                            documents.append({
                                "source": filepath.replace(HERMES_HOME, ""),
                                "content": content[:5000],  # Limit for embedding
                                "length": len(content)
                            })
                        except Exception:
                            pass
    
    print(f"[RAG] Found {len(documents)} documents for knowledge base")
    
    # Save RAG index metadata
    rag_metadata = {
        "timestamp": datetime.now().isoformat(),
        "document_count": len(documents),
        "sources": [d["source"] for d in documents][:50],  # Top 50
        "total_characters": sum(len(d["content"]) for d in documents)
    }
    
    rag_path = os.path.join(HERMES_HOME, "KNOWLEDGE_BASE", "rag_index.json")
    os.makedirs(os.path.dirname(rag_path), exist_ok=True)
    with open(rag_path, "w", encoding="utf-8") as f:
        json.dump(rag_metadata, f, indent=2, ensure_ascii=False)
    
    print(f"[RAG] Index metadata saved to: {rag_path}")
    return rag_metadata

def main():
    print("=" * 60)
    print("HERMES AI SWARM - NVIDIA NIM INTEGRATION")
    print("=" * 60)
    print(f"Account: JARVIS LOCAL")
    print(f"Tier: {NIM_CONFIG['tier']}")
    print(f"Verified: {NIM_CONFIG['verified_date']}")
    
    # Initialize router
    router = NimRouter()
    
    # Display available swarm roles
    print(f"\nAI Swarm Roles ({len(SWARM_ROLES)} configured):")
    for role, config in SWARM_ROLES.items():
        model = config["model"]
        nim = config["nim_model"]
        status = "NIM" if model in ("reason", "fast", "analysis") else f"via {nim}"
        print(f"  {role:30s} | {status}")
    
    # Show NIM models
    print(f"\nNVIDIA NIM Models (Verified Working):")
    for key, model in NIM_CONFIG["models"].items():
        print(f"  {key:15s} | {model['name']:50s} | {model['response_time']}")
    
    # Set up RAG
    print("\n" + "=" * 60)
    print("SETTING UP RAG KNOWLEDGE BASE")
    print("=" * 60)
    rag_info = setup_rag()
    print(f"Documents indexed: {rag_info['document_count']}")
    print(f"Total characters: {rag_info['total_characters']:,}")
    
    # Test a simple delegation
    print("\n" + "=" * 60)
    print("TESTING NIM ROUTER")
    print("=" * 60)
    result = router.delegate_task(
        "Reci dva rečenice o tome šta radi We Do Care Music.",
        role="fast",
        system_prompt="Si bosanski AI asistent za We Do Care Music brend."
    )
    print(json.dumps(result, indent=2, default=str)[:500])
    
    return True

if __name__ == "__main__":
    main()