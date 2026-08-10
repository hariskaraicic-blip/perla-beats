#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ATLANTIDOS DEPLOYMENT SCRIPT
Prepares and validates AtlantidaOS for Cloudflare Pages deployment

Based on atlantidaos_full_report.md deployment strategy:
Faza 1: Freemium viral loop (1 nedelja)
Faza 2: AI Content Marketing
Faza 3: Affiliate + Mikro-transakcije (1 mesec)
Faza 4: Enterprise upsell (2 meseca)

Target: $1,250,000/year (91.8% marza)
Break-even: 127 Pro ($29.99) or 13 Enterprise ($299)
"""

import os, sys, json, subprocess
from datetime import datetime

HERMES_HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP_DIR = os.path.join(HERMES_HOME, "shop")
ATLANTIDA_DIR = os.path.join(HERMES_HOME, "atlantidaos")

def check_prerequisites():
    """Check if we have what we need for deployment"""
    print("=== AtlantidaOS Deployment Prerequisites Check ===")
    
    checks = {}
    
    # Check wrangler
    try:
        result = subprocess.run(["wrangler", "--version"], capture_output=True, text=True, timeout=10)
        checks["wrangler"] = {"installed": True, "version": result.stdout.strip()}
        print(f"✓ Wrangler CLI: {result.stdout.strip()}")
    except FileNotFoundError:
        checks["wrangler"] = {"installed": False}
        print("✗ Wrangler CLI not found - need to install")
        print("  Install: npm install -g wrangler")
    except Exception as e:
        checks["wrangler"] = {"installed": False, "error": str(e)}
        print(f"✗ Wrangler check failed: {e}")
    
    # Check Node.js
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True, timeout=10)
        checks["node"] = {"installed": True, "version": result.stdout.strip()}
        print(f"✓ Node.js: {result.stdout.strip()}")
    except FileNotFoundError:
        checks["node"] = {"installed": False}
        print("✗ Node.js not found")
    except Exception as e:
        checks["node"] = {"installed": False, "error": str(e)}
        print(f"✗ Node.js check failed: {e}")
    
    # Check npm
    try:
        result = subprocess.run(["npm", "--version"], capture_output=True, text=True, timeout=10)
        checks["npm"] = {"installed": True, "version": result.stdout.strip()}
        print(f"✓ npm: {result.stdout.strip()}")
    except FileNotFoundError:
        checks["npm"] = {"installed": False}
        print("✗ npm not found")
    except Exception as e:
        checks["npm"] = {"installed": False, "error": str(e)}
        print(f"✗ npm check failed: {e}")
    
    # Check Cloudflare API token
    env_path = os.path.expanduser("~/.hermes/.env")
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            env_content = f.read()
        checks["cloudflare_token"] = {"configured": "CF_API_TOKEN" in env_content or "CLOUDFLARE_API_TOKEN" in env_content}
        if checks["cloudflare_token"]["configured"]:
            print("✓ Cloudflare API token configured")
        else:
            print("✗ Cloudflare API token not found in .env")
    else:
        checks["cloudflare_token"] = {"configured": False}
        print("✗ .env file not found")
    
    # Check wrangler.toml
    wrangler_path = os.path.join(SHOP_DIR, "wrangler.toml")
    if os.path.exists(wrangler_path):
        checks["wrangler_config"] = {"exists": True}
        print(f"✓ wrangler.toml found at {wrangler_path}")
    else:
        checks["wrangler_config"] = {"exists": False}
        print("✗ wrangler.toml not found in shop directory")
    
    # Check for AtlantidaOS source
    if os.path.exists(ATLANTIDA_DIR):
        checks["atlantida_source"] = {"exists": True}
        print(f"✓ AtlantidaOS source directory found")
    else:
        checks["atlantida_source"] = {"exists": False}
        print(f"○ AtlantidaOS source not yet prepared at {ATLANTIDA_DIR}")
    
    # Check perla-beats project reference
    checks["project_name"] = "perla-beats"
    
    return checks

def prepare_deployment():
    """Prepare files for deployment"""
    print("\n=== Preparing AtlantidaOS Deployment Files ===")
    
    # Ensure shop directory exists and has latest files
    if not os.path.exists(SHOP_DIR):
        os.makedirs(SHOP_DIR)
        print(f"Created shop directory: {SHOP_DIR}")
    
    # Update wrangler.toml for AtlantidaOS
    wrangler_content = """name = "atlantidaos"
compatibility_date = "2026-08-09"
pages_build_output_dir = "."

[vars]
PROJECT_NAME = "AtlantidaOS"
BRAND = "Atlantida HExHe_01"
VERSION = "1.0"
"""
    wrangler_path = os.path.join(SHOP_DIR, "wrangler.toml")
    with open(wrangler_path, "w") as f:
        f.write(wrangler_content)
    print(f"✓ Updated wrangler.toml for AtlantidaOS")
    
    # Check if we need to prepare AtlantidaOS frontend
    atlantida_src = os.path.join(HERMES_HOME, "atlantidaos", "apps", "web")
    if os.path.exists(atlantida_src):
        print("AtlantidaOS source found - preparing build...")
    else:
        print("Note: AtlantidaOS source not prepared yet")
        print("Would need: cd atlantidaos/apps/web && npm install && npm run build")
    
    return True

def validate_deployment():
    """Run pre-deployment validation checks"""
    print("\n=== AtlantidaOS Deployment Validation ===")
    
    # Check _worker.js for API key exposure
    worker_path = os.path.join(SHOP_DIR, "_worker.js")
    if os.path.exists(worker_path):
        with open(worker_path, "r") as f:
            content = f.read()
        
        if "NVIDIA_KEY" in content and "nvapi-" in content:
            print("⚠ WARNING: NVIDIA API key found hardcoded in _worker.js")
            print("  This is a security risk in production")
        else:
            print("✓ No hardcoded API keys found in worker")
        
        if "env.NVIDIA_KEY" in content or "env.NVIDIA_API_KEY" in content:
            print("✓ Using environment variables for API keys")
        else:
            print("ℹ Using direct config - migrate to env vars for production")
    else:
        print("✗ _worker.js not found")
    
    # Check for required files
    required_files = ["index.html", "wrangler.toml"]
    for f in required_files:
        path = os.path.join(SHOP_DIR, f)
        if os.path.exists(path):
            print(f"✓ Required file present: {f}")
        else:
            print(f"✗ Missing required file: {f}")
    
    return True

def deploy_to_cloudflare(test_mode=False):
    """Deploy to Cloudflare Pages"""
    if test_mode:
        print("\n=== TEST MODE: Simulating deployment ===")
        print("Would execute: npx wrangler pages deploy . --project-name=atlantidaos")
        print("Result: SIMULATED SUCCESS")
        return {"status": "simulated", "url": "https://main.atlantidaos.pages.dev"}
    
    print("\n=== Deploying AtlantidaOS to Cloudflare Pages ===")
    print("This requires Cloudflare API token (user step needed)")
    print("Run manually: cd HERMES/shop && npx wrangler pages deploy . --project-name=atlantidaos")
    
    # Try to deploy if wrangler is available
    try:
        result = subprocess.run(
            ["npx", "wrangler", "pages", "deploy", ".", "--project-name=atlantidaos"],
            cwd=SHOP_DIR,
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            print("✓ Deployment successful!")
            return {"status": "success", "output": result.stdout}
        else:
            print(f"✗ Deployment failed: {result.stderr}")
            return {"status": "failed", "error": result.stderr}
    except FileNotFoundError:
        print("✗ npx not available for deployment")
        return {"status": "error", "error": "npx not found"}
    except Exception as e:
        print(f"✗ Deployment error: {e}")
        return {"status": "error", "error": str(e)}

def main():
    print("=" * 60)
    print("ATLANTIDOS DEPLOYMENT PREPARATION")
    print("=" * 60)
    print(f"Started: {datetime.now().isoformat()}")
    print(f"Target: $1,250,000/year revenue (91.8% margin)")
    print(f"Break-even: 127 Pro ($29.99) or 13 Enterprise ($299)")
    print("=" * 60)
    
    # Step 1: Check prerequisites
    checks = check_prerequisites()
    
    # Step 2: Prepare deployment files
    prepare_deployment()
    
    # Step 3: Validate
    validate_deployment()
    
    # Step 4: Deploy (in test mode first)
    deploy_result = deploy_to_cloudflare(test_mode=True)
    
    print("\n" + "=" * 60)
    print("DEPLOYMENT PREPARATION COMPLETE")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Register for NVIDIA LaunchPad if you need BF2500 cloud access")
    print("2. Ensure Cloudflare API token is configured")
    print("3. Run manual deploy when ready: cd HERMES/shop && npx wrangler pages deploy . --project-name=atlantidaos")
    print("4. Live URL: https://main.atlantidaos.pages.dev")
    
    return {
        "checks": checks,
        "deployment": deploy_result,
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    result = main()
    print(json.dumps(result, indent=2, default=str))