# HERMES Command Center — Security

## Security Rules (per spec §9)

All enforced in `command_center/policy.py` and `command_center/approvals.py`.

### Rule 1 — Least Privilege

Agents receive only permissions necessary for their current task.
Permission registry in `policy.py`:

| Agent Role      | Permissions (examples)                          |
|-----------------|------------------------------------------------|
| orchestrator    | goal:*, task:*, approval:request, checkpoint:* |
| coder           | write:workspace, write:CORE, execute:terminal   |
| reviewer        | read:secrets, code:review, security:audit      |
| security        | scan:secrets, audit:log, security:report       |
| devops          | deploy:cloudflare, restart:services             |
| hardware        | disk:cleanup, system:monitor                    |
| researcher      | network:read, search:external                   |
| debugger        | debug:trace, root:cause                         |
| memory          | write:memory, memory:search                    |
| skill_engineer  | write:skills, register:skills                   |

**No admin role by default** — deny by default.

### Rule 2 — Deny by Default

Unknown actions are denied until explicitly allowed. The `PolicyEngine.evaluate()`
method always checks the allowlist first. If a permission is not explicitly
granted to an agent, the command is blocked.

### Rule 3 — Never Expose Secrets

API keys, passwords, private keys, and tokens must never appear in:
- logs
- prompts
- task descriptions
- memory
- frontend output
- Git commits

**Implementation**: `policy.py` contains `SECRET_PATTERNS` — a list of regex
patterns that detect leaked secrets:
- `nvapi-[A-Za-z0-9_-]{40,}`  (NVIDIA API keys)
- `sk-[A-Za-z0-9]{20,}`      (OpenAI/DeepSeek keys)
- `AKIA[A-Z0-9]{16}`         (AWS keys)
- `ghp_[A-Za-z0-9]{36}`      (GitHub tokens)
- `xox[baprs]-...`            (Slack tokens)
- `MISTRAL_API_KEY=`, `NVIDIA_API_KEY=`, `XAI_API_KEY=` (env var patterns)
- `password=`, `secret=`, `token=` (generic patterns)

Any command containing a secret pattern is **immediately rejected** and the
command in the response is redacted to `***REDACTED***`.

### Rule 4 — Validate Commands

Before execution, every command goes through:
```
command → deny check → secret check → permission check → risk classification → approval if necessary → execute → capture result
```

**Deny-always patterns** (never allowed, no exceptions):
- `rm -rf /` — recursive root deletion
- `format` — disk format
- `dd if=/dev/zero of=` — disk wipe
- `shutdown` / `reboot` — system power control
- `chmod 777` — world-writable
- `:(){ :|:& };:` — fork bomb

### Rule 5 — Audit Everything

All significant actions are recorded in `audit_log` table:
- actor (who/what)
- action (what)
- target (what was affected)
- details (why)
- timestamp (when)
- outcome (success/failure/denied/error)

### Rule 6 — Never Silently Bypass Failures

- `AgentRuntime` detects crashes and saves checkpoints before restarting
- `ProviderManager` tries fallback providers on failure
- `TaskEngine.retry()` re-runs failed tasks with attempt counting
- `ApprovalEngine` rejects expired approvals

## Approval Layer (spec §8)

Potentially destructive or external actions require human approval.

**Actions requiring approval by default**:
- production_deploy, deploy_shop
- delete_file, rm, delete
- send_external_message, send_message
- push_protected_branch, git_push
- remote_sudo, sudo
- firewall_change, netsh advfirewall
- credential_change, set_key, set_secret
- infrastructure_destroy, destroy
- irreversible_hardware
- open_target_exe, run_program
- shop_deploy

**Risk classification**:
- **critical**: `rm -rf /`, `sudo`, `format`, `dd if=/dev/zero`
- **high**: `deploy`, `wrangler`, `git push`, `net user`
- **medium**: `rm [file]`, `send email`
- **low**: everything else

**Approval expiry**: Approvals expire after 24 hours by default.
`is_expired()` checks the `expires_at` timestamp. Expired approvals
cannot be approved — they must be re-requested.

## SSH Node Security (spec §16)

- Host verification: only registered nodes can be executed on
- Authenticated connections: SSH key-based auth (`-i key_path`)
- ssh_policy controls access: `restricted` (default) | `standard` | `admin`
- Admin SSH policy **requires explicit approval** before execution
- Command auditing: every command logged with user, agent, task, goal
- Timeout handling: 30-second default timeout per command
- Session logging: all commands and results persisted

## API Key Management

API keys are stored in `%LOCALAPPDATA%\hermes\.env` — **never** in source code.
The orchestrator loads them at runtime. The command center code does not
log or expose key values.

## Safe Command Examples

```python
# Safe — read-only, allowed
pe.evaluate("ls /tmp", agent_id="coder")
→ {"allowed": True, "risk_level": "low", "approval_required": False}

# Blocked — contains secret
pe.evaluate("echo nvapi-abc123def456...")
→ {"allowed": False, "risk_level": "critical", 
   "reason": "Command contains potential API key/secret — BLOCKED by Rule 3"}

# Blocked — deny-always
pe.evaluate("rm -rf /")
→ {"allowed": False, "risk_level": "critical",
   "reason": "Command matches deny-always pattern"}

# Approval required
pe.evaluate("wrangler pages deploy", action="shop_deploy")
→ {"allowed": True, "risk_level": "high", "approval_required": True}
```
