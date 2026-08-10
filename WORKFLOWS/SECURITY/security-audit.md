# Security Audit Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** SECURITY
**Golden Baseline:** v1.0+

---

## PURPOSE

Comprehensive security audit of projects and infrastructure.

## INPUTS

- Project paths to audit
- Scan scope (code, dependencies, containers, infrastructure)
- Compliance requirements

## OUTPUTS

- `security-audit-report.md` - Executive summary
- `vulnerabilities.json` - Machine-readable findings
- `remediation-plan.md` - Prioritized remediation
- `compliance-report.md` - Compliance assessment

## PREREQUISITES

- Trivy, Grype, or Syft installed
- CodeQL or Semgrep installed
- GitLeaks or TruffleHog installed
- Checkov or Terrascan installed
- Docker daemon (for container scanning)

## STEPS

### Phase 1: Static Application Security Testing (SAST)
```bash
# CodeQL analysis
for project in $(cat projects.txt); do
  codeql database create "$project/codeql-db" --language=javascript,typescript,python --source-root="$project"
  codeql database analyze "$project/codeql-db" --format=sarif-latest --output="$project/codeql-results.sarif"
done

# Semgrep scan
semgrep scan --config=auto --json --output=semgrep-results.json /target/path

# Custom rules
semgrep scan --config=p/security-audit --json --output=security-findings.json /target/path
```

### Phase 2: Software Composition Analysis (SCA)
```bash
# Dependency scanning
for project in $(cat projects.txt); do
  # npm/pnpm
  if [ -f "$project/package.json" ]; then
    cd "$project"
    npm audit --json > npm-audit.json 2>/dev/null || true
    pnpm audit --json > pnpm-audit.json 2>/dev/null || true
  fi
  
  # Python
  if [ -f "$project/requirements.txt" ] || [ -f "$project/pyproject.toml" ]; then
    pip-audit --format=json --output=pip-audit.json 2>/dev/null || true
    pip-audit --desc --format=json --output=pip-audit-desc.json 2>/dev/null || true
  fi
  
  # Python with pip-audit
  pip-audit -r requirements.txt --format=json --output=pip-audit.json 2>/dev/null || true
  
  # Go
  if [ -f "$project/go.mod" ]; then
    govulncheck ./... > govulncheck.txt 2>/dev/null || true
  fi
  
  # Rust
  if [ -f "$project/Cargo.toml" ]; then
    cargo audit --json > cargo-audit.json 2>/dev/null || true
  fi
done
```

### Phase 3: Container Security
```bash
# Trivy scan
for image in $(cat images.txt); do
  trivy image --severity HIGH,CRITICAL --format json --output "trivy-$image.json" "$image"
  trivy image --scanners vuln,secret,config --format sarif --output "trivy-sarif-$image.sarif" "$image"
done

# Grype
grype dir:/target/path --output json > grype-results.json

# Syft SBOM
syft dir:/target/path -o spdx-json=sbom.spdx.json
syft dir:/target/path -o cyclonedx-json=sbom.cyclonedx.json
```

### Phase 4: Secret Detection
```bash
# GitLeaks
gitleaks detect --source="/target/path" --report-format=json --report-path=gitleaks-report.json

# TruffleHog
trufflehog filesystem /target/path --json > trufflehog-results.json

# Custom patterns
grep -r "sk_live_\|rk_live_\|sk_test_\|AKIA[A-Z0-9]\{16\}\|ghp_[a-zA-Z0-9]\{36\}\|gho_[a-zA-Z0-9]\{36\}\|ghu_[a-zA-Z0-9]\{36\}\|ghs_[a-zA-Z0-9]\{36\}" /target/path --exclude-dir=.git --exclude-dir=node_modules > potential-secrets.txt
```

### Phase 5: Infrastructure as Code Security
```bash
# Checkov
checkov -d /target/path --framework terraform,cloudformation,kubernetes,helm,serverless --output json --output-file-path checkov-results.json

# Terrascan
terrascan scan -d /target/path -o json > terrascan-results.json

# KICS
kICS scan -p /target/path -o json -o kics-results.json
```

### Phase 5: Runtime Security
```bash
# Falco rules check
falco --list

# Kubernetes security
kubectl get pods --all-namespaces -o json | jq '.items[] | select(.spec.containers[].securityContext.privileged == true) | .metadata.name' > privileged-pods.txt
kubectl get pods --all-namespaces -o json | jq '.items[] | select(.spec.containers[].securityContext.runAsUser == 0) | .metadata.name' > root-containers.txt
```

### Phase 6: Compliance Checks
```bash
# CIS Benchmarks
# CIS Docker Benchmark
docker run --rm -it --net host --pid host --userns host --cap-add audit_control \
  -e DOCKER_CONTENT_TRUST=$DOCKER_CONTENT_TRUST \
  -v /etc:/etc:ro \
  -v /usr/bin/docker-containerd:/usr/bin/docker-containerd:ro \
  -v /usr/bin/docker-runc:/usr/bin/docker-runc:ro \
  -v /var/lib:/var/lib:ro \
  -v /var/run/docker.sock:/var/run/docker.sock:ro \
  --label docker_bench_security \
  docker/docker-bench-security

# CIS Kubernetes Benchmark
kube-bench run --targets master,node --version 1.28 --json > kube-bench-results.json
```

### Phase 7: Reporting
Generate:
1. `security-audit-report.md` - Executive summary with risk scores
2. `vulnerabilities.json` - All findings in machine-readable format
3. `remediation-plan.md` - Prioritized remediation with effort estimates
4. `compliance-report.md` - CIS, NIST, SOC2, PCI-DSS mapping

## VALIDATION

- [ ] All scanners executed
- [ ] False positive rate < 10%
- [ ] Critical findings triaged
- [ ] Remediation plan prioritized
- [ ] Reports generated

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Scanner timeout | Increase timeout, retry |
| OOM | Increase memory, reduce concurrency |
| False positives | Tune rules, add exceptions |

## COMPLETION CHECKLIST

- [ ] SAST complete
- [ ] SCA complete
- [ ] Container scan complete
- [ ] Secret scan complete
- [ ] IaC scan complete
- [ ] Compliance mapped
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*