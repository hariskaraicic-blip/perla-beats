#!/usr/bin/env python3
"""
HERMES Command Center — Provider Manager

Common interface for LLM providers: NIM, xAI, Mistral, Ollama.
Supports fallback chains. Provider selection considers:
  - availability, latency, capability, cost, task requirements, model limits

Per spec §15:
  Primary provider → failure → compatible fallback → continue
  Never switch if it would violate task requirements or privacy constraints.
"""
import os
import sys
import time
import json
import urllib.request
import urllib.error
from datetime import datetime, timezone
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import HermesDB, _now, _uid

# Provider capability matrix — which models support which tasks
PROVIDER_CAPABILITIES = {
    "nvidia": {
        "models": {
            "nvidia/llama-3.3-nemotron-super-49b-v1.5": {"rpm": 40, "latency_s": 9.6,
                                                         "cost_per_1k": 0.0, "verified": True},
            "nvidia/nemotron-3-nano-30b-a3b": {"rpm": 40, "latency_s": 0.6,
                                              "cost_per_1k": 0.0, "verified": True},
            "nvidia/llama-3.3-70b-instruct": {"rpm": 40, "latency_s": 5.0,
                                               "cost_per_1k": 0.0, "verified": True},
        },
        "base_url": "https://integrate.api.nvidia.com/v1",
        "api_key_env": "NVIDIA_API_KEY",
    },
    "mistral": {
        "models": {
            "mistral-large-latest": {"rpm": 60, "latency_s": 2.0,
                                      "cost_per_1k": 0.0, "verified": True},
            "mistral-medium-latest": {"rpm": 60, "latency_s": 1.5,
                                       "cost_per_1k": 0.0, "verified": True},
        },
        "base_url": "https://api.mistral.ai/v1",
        "api_key_env": "MISTRAL_API_KEY",
    },
    "xai": {
        "models": {
            "grok-3-mini": {"rpm": 30, "latency_s": 1.5,
                             "cost_per_1k": 0.0, "verified": True},
        },
        "base_url": "https://api.x.ai/v1",
        "api_key_env": "XAI_API_KEY",
    },
    "ollama": {
        "models": {
            "qwen2.5-coder:3b": {"rpm": 0, "latency_s": 5.0,
                                  "cost_per_1k": 0.0, "verified": True},
            "llama3.2:3b": {"rpm": 0, "latency_s": 3.0,
                             "cost_per_1k": 0.0, "verified": True},
            "hermes3:3b": {"rpm": 0, "latency_s": 4.0,
                            "cost_per_1k": 0.0, "verified": True},
        },
        "base_url": "http://127.0.0.1:11434/api",
        "api_key_env": "",
    },
}

# Role → provider + model mapping (per ARHITEKTURA.md routing table)
ROLE_ROUTING = {
    "reason":   {"provider": "nvidia", "model": "nvidia/llama-3.3-nemotron-super-49b-v1.5"},
    "fast":     {"provider": "nvidia", "model": "nvidia/nemotron-3-nano-30b-a3b"},
    "analysis": {"provider": "nvidia", "model": "nvidia/llama-3.3-70b-instruct"},
    "code":     {"provider": "mistral", "model": "mistral-large-latest"},
    "creative": {"provider": "xai", "model": "grok-3-mini"},
    "voice":    {"provider": "nemo", "model": "stt_en_conformer_ctc_small"},
    "local":    {"provider": "ollama", "model": "qwen2.5-coder:3b"},
}

# Fallback chains per role
FALLBACK_CHAINS = {
    "reason":   ["nvidia", "mistral", "xai", "ollama"],
    "fast":     ["nvidia", "mistral", "ollama"],
    "analysis": ["nvidia", "mistral"],
    "code":     ["mistral", "nvidia", "ollama"],
    "creative": ["xai", "mistral", "nvidia"],
    "voice":    ["nemo"],
    "local":    ["ollama"],
}


class ProviderManager:
    """
    Manages LLM provider selection, availability checking, and fallback.
    """

    def __init__(self, db: HermesDB = None, event_bus=None):
        self.db = db or HermesDB()
        self.event_bus = event_bus
        self._cache = {}  # provider -> last check result
        self._cache_ttl = 30  # seconds

    def _emit(self, event_type, aggregate_id, payload):
        if self.event_bus:
            return self.event_bus.emit(event_type, "run", aggregate_id, payload)

    def _load_api_key(self, provider: str, api_key_env: str) -> str:
        """Load API key from environment or .env file."""
        key = os.environ.get(api_key_env, "")
        if key:
            return key
        # Try .env files
        env_paths = [
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "hermes", ".env"),
            os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env"),
        ]
        for ep in env_paths:
            try:
                if os.path.exists(ep):
                    with open(ep, encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            if line and not line.startswith("#") and "=" in line:
                                k, v = line.split("=", 1)
                                if k.strip() == api_key_env:
                                    return v.strip()
            except Exception:
                continue
        return ""

    def check_health(self, provider: str) -> dict:
        """Check if a provider is reachable. Cached for TTL seconds."""
        now = time.time()
        if provider in self._cache:
            entry = self._cache[provider]
            if now - entry["timestamp"] < self._cache_ttl:
                return entry["result"]

        info = PROVIDER_CAPABILITIES.get(provider, {})
        if not info:
            result = {"provider": provider, "healthy": False, "error": "unknown provider"}
        elif provider == "ollama":
            result = self._check_ollama(info)
        else:
            # Add provider_name to info for _check_http
            info = dict(info)  # copy to avoid mutating the global
            info["provider_name"] = provider
            result = self._check_http(info)

        self._cache[provider] = {"timestamp": now, "result": result}
        return result

    def _check_ollama(self, info: dict) -> dict:
        try:
            url = info["base_url"] + "/tags"
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, timeout=5) as r:
                ok = r.status == 200
            return {"provider": "ollama", "healthy": ok, "status_code": r.status}
        except Exception as e:
            return {"provider": "ollama", "healthy": False, "error": str(e)}

    def _check_http(self, info: dict) -> dict:
        provider = info.get("provider_name", "unknown")
        api_key_env = info.get("api_key_env", "")
        key = self._load_api_key(provider, api_key_env)
        try:
            url = info.get("base_url", "").rstrip("/") + "/models"
            headers = {"Authorization": f"Bearer {key}"} if key else {}
            req = urllib.request.Request(url, method="GET", headers=headers)
            with urllib.request.urlopen(req, timeout=5) as r:
                ok = r.status in (200, 401)
                healthy = r.status == 200
            return {"provider": provider, "healthy": healthy,
                    "status_code": r.status, "has_key": bool(key)}
        except urllib.error.HTTPError as e:
            return {"provider": provider, "healthy": e.code == 200,
                    "error": f"HTTP {e.code}", "has_key": bool(key)}
        except Exception as e:
            return {"provider": provider, "healthy": False, "error": str(e),
                    "has_key": bool(key)}

    def select(self, role: str, task_type: str = None) -> dict:
        """
        Select the best provider+model for a role.
        Tries primary first, falls back through the chain.
        """
        routing = ROLE_ROUTING.get(role, ROLE_ROUTING["fast"])
        fallback_chain = FALLBACK_CHAINS.get(role, FALLBACK_CHAINS["fast"])

        # Try primary first
        result = self.check_health(routing["provider"])
        if result.get("healthy"):
            return {"provider": routing["provider"], "model": routing["model"],
                    "source": "primary"}

        # Try fallbacks
        for fb_provider in fallback_chain:
            if fb_provider == routing["provider"]:
                continue  # already tried
            fb_info = PROVIDER_CAPABILITIES.get(fb_provider, {})
            if fb_provider == "ollama":
                fb_routing = {"provider": "ollama", "model": "qwen2.5-coder:3b"}
            elif fb_provider == "mistral":
                fb_routing = {"provider": "mistral", "model": "mistral-large-latest"}
            elif fb_provider == "nvidia":
                fb_routing = {"provider": "nvidia", "model": "nvidia/nemotron-3-nano-30b-a3b"}
            elif fb_provider == "xai":
                fb_routing = {"provider": "xai", "model": "grok-3-mini"}
            else:
                continue
            result = self.check_health(fb_provider)
            if result.get("healthy"):
                return {"provider": fb_routing["provider"], "model": fb_routing["model"],
                        "source": f"fallback:{fb_provider}"}

        # All failed — return primary with error
        return {"provider": routing["provider"], "model": routing["model"],
                "source": "none_healthy", "error": "all providers unavailable"}

    def ask(self, prompt: str, role: str = "fast", max_tokens: int = 800,
            system: str = None, skip_fallback: bool = False) -> dict:
        """
        Send a prompt to the selected provider for the given role.
        Returns {status, provider, model, response, latency, usage}.
        Implements fallback on failure (spec §15).
        """
        routing = ROLE_ROUTING.get(role, ROLE_ROUTING["fast"])
        fallback_chain = FALLBACK_CHAINS.get(role, FALLBACK_CHAINS["fast"])
        tried = set()

        for provider in fallback_chain:
            if provider in tried:
                continue
            tried.add(provider)
            info = PROVIDER_CAPABILITIES.get(provider, {})
            if not info:
                continue
            # Select model for this provider+role
            if provider == routing["provider"]:
                model = routing["model"]
            elif provider in ("nvidia",):
                model = "nvidia/nemotron-3-nano-30b-a3b"
            elif provider in ("mistral",):
                model = "mistral-large-latest"
            elif provider in ("xai",):
                model = "grok-3-mini"
            elif provider == "ollama":
                model = "qwen2.5-coder:3b"
            else:
                model = list(info.get("models", {}).keys())[0]

            # Check health — skip if unhealthy and we have alternatives
            health = self.check_health(provider)
            if not health.get("healthy"):
                result = {"status": "error", "error": f"{provider} unhealthy: {health.get('error', 'unreachable')}",
                          "provider": provider, "model": model, "role": role,
                          "fallback_used": provider != routing["provider"]}
                if skip_fallback or len(tried) == len(fallback_chain):
                    return result
                continue

            start = time.time()
            if provider == "nvidia":
                result = self._ask_nvidia(prompt, model, max_tokens, system)
            elif provider == "mistral":
                result = self._ask_mistral(prompt, model, max_tokens, system)
            elif provider == "xai":
                result = self._ask_xai(prompt, model, max_tokens, system)
            elif provider == "ollama":
                result = self._ask_ollama(prompt, model, max_tokens, system)
            else:
                result = {"status": "error", "error": f"Unknown provider: {provider}"}

            result["provider"] = provider
            result["model"] = model
            result["latency"] = f"{time.time() - start:.1f}s"
            result["role"] = role

            if result.get("status") == "success":
                # Record cost
                if self.db and "usage" in result:
                    usage = result["usage"]
                    input_tokens = usage.get("prompt_tokens", 0) if isinstance(usage, dict) else 0
                    output_tokens = usage.get("completion_tokens", 0) if isinstance(usage, dict) else 0
                    est_cost = (input_tokens * 0.0 + output_tokens * 0.0)
                    self.db.cost_record(None, provider, model, input_tokens,
                                        output_tokens, est_cost)
                self._emit("tool.completed", _uid("run"), {
                    "provider": provider, "model": model, "role": role,
                    "latency": result["latency"], "status": "success",
                    "fallback_used": provider != routing["provider"],
                })
                return result
            # Failed — try next provider in fallback chain
            result["fallback_used"] = provider != routing["provider"]

            if skip_fallback or len(tried) == len(fallback_chain):
                self.db.audit_log(actor="system", action="provider.ask_failed",
                                  target=role, details={"provider": provider,
                                  "error": result.get("error", "")[:200]}, outcome="failure")
                return result

            self._emit("provider.fallback", _uid("run"), {
                "from": provider, "error": result.get("error", ""),
                "next_provider": fallback_chain[len(tried)] if len(tried) < len(fallback_chain) else None,
            })
            self.db.audit_log(actor="system", action="provider.fallback",
                              target=role, details={"from": provider,
                              "error": result.get("error", "")[:200]}, outcome="retry")

        return {"status": "error", "error": "all providers exhausted",
                "provider": routing["provider"], "model": routing["model"],
                "role": role}

    def _ask_nvidia(self, prompt, model, max_tokens, system):
        key = self._load_api_key("nvidia", "NVIDIA_API_KEY")
        if not key:
            return {"status": "error", "error": "No NVIDIA_API_KEY"}
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        body = json.dumps({
            "model": model, "messages": messages,
            "max_tokens": max_tokens, "temperature": 0.3,
        }).encode()
        req = urllib.request.Request(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            data=body,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read())
            msg = data["choices"][0]["message"]
            txt = msg.get("content")
            if not txt:
                rc = (msg.get("reasoning_content") or "").strip()
                # Try to extract final answer from reasoning
                for marker in ("```", "Final answer:", "Konacan odgovor:"):
                    if marker in rc:
                        txt = rc.split(marker)[-1].strip()
                        break
                else:
                    import re
                    paras = [p.strip() for p in rc.split("\n\n") if p.strip()]
                    txt = paras[-1] if paras else rc
            return {
                "status": "success",
                "response": txt.strip(),
                "usage": data.get("usage", {}),
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def _ask_mistral(self, prompt, model, max_tokens, system):
        key = self._load_api_key("mistral", "MISTRAL_API_KEY")
        if not key:
            return {"status": "error", "error": "No MISTRAL_API_KEY"}
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        body = json.dumps({
            "model": model, "messages": messages,
            "max_tokens": max_tokens, "temperature": 0.3,
        }).encode()
        req = urllib.request.Request(
            "https://api.mistral.ai/v1/chat/completions",
            data=body,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read())
            txt = data["choices"][0]["message"]["content"]
            return {"status": "success", "response": txt.strip(),
                    "usage": data.get("usage", {})}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def _ask_xai(self, prompt, model, max_tokens, system):
        key = self._load_api_key("xai", "XAI_API_KEY")
        if not key:
            return {"status": "error", "error": "No XAI_API_KEY"}
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        body = json.dumps({
            "model": model, "messages": messages,
            "max_tokens": max_tokens, "temperature": 0.7,
        }).encode()
        req = urllib.request.Request(
            "https://api.x.ai/v1/chat/completions",
            data=body,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read())
            txt = data["choices"][0]["message"].get("content", "")
            return {"status": "success", "response": txt.strip(),
                    "usage": data.get("usage", {})}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def _ask_ollama(self, prompt, model, max_tokens, system):
        try:
            body = json.dumps({
                "model": model, "messages": [
                    ({"role": "system", "content": system} if system else {}),
                    {"role": "user", "content": prompt},
                ] if system else [{"role": "user", "content": prompt}],
                "stream": False,
            }).encode()
            req = urllib.request.Request(
                "http://127.0.0.1:11434/api/chat",
                data=body,
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read())
            txt = data.get("message", {}).get("content", "")
            # Normalize usage to match other providers
            eval_count = data.get("eval_count", 0)
            prompt_tokens = data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
            return {"status": "success", "response": txt.strip(),
                    "usage": {"prompt_tokens": prompt_tokens,
                              "completion_tokens": eval_count}}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def list_healthy(self) -> list[str]:
        """List all healthy providers."""
        healthy = []
        for provider in PROVIDER_CAPABILITIES:
            result = self.check_health(provider)
            if result.get("healthy"):
                healthy.append(provider)
        return healthy
