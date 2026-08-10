# DevOps Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** DEVOPS
**Golden Baseline:** v1.0+

---

## PURPOSE

Comprehensive DevOps workflow covering infrastructure, CI/CD, monitoring, and operations.

## INPUTS

- Infrastructure repository
- Application repositories
- Cloud provider credentials
- Monitoring stack

## OUTPUTS

- `devops-infrastructure-report.md` - Infrastructure assessment
- `devops-pipeline-report.md` - Pipeline health
- `devops-monitoring-report.md` - Monitoring coverage
- `devops-security-report.md` - Security posture
- `devops-workflow-report.md` - Executive summary

## PREREQUISITES

- Cloud provider CLI (AWS CLI, gcloud, az)
- Kubernetes CLI (kubectl, helm)
- Terraform 1.5+
- Monitoring tools (Prometheus, Grafana, Loki)
- GitHub/GitLab CLI

## STEPS

### Phase 1: Infrastructure Assessment

#### Cloud Resource Inventory
```bash
# AWS
aws resourcegroupstaggingapi get-resources --tag-filters Key=Environment,Values=production --output json > aws-resources.json

# GCP
gcloud asset export --project=$PROJECT_ID --content-type=RESOURCE --output-path=gcp-resources.json

# Azure
az resource list --query "[].{name:name, type:type, location:location, resourceGroup:resourceGroup}" --output json > azure-resources.json
```

#### Kubernetes Cluster Audit
```bash
# Cluster info
kubectl cluster-info
kubectl version --short

# Node health
kubectl get nodes -o wide
kubectl describe nodes | grep -E "(Conditions|Capacity|Allocatable|Kubelet Version)"

# Workloads
kubectl get pods --all-namespaces -o wide
kubectl get deployments --all-namespaces
kubectl get statefulsets --all-namespaces
kubectl get daemonsets --all-namespaces

# Resources
kubectl top nodes
kubectl top pods --all-namespaces --sort-by=memory

# Network
kubectl get svc --all-namespaces
kubectl get ingress --all-namespaces
kubectl get networkpolicies --all-namespaces

# Storage
kubectl get pv,pvc --all-namespaces
kubectl get storageclass
```

#### Infrastructure as Code Audit
```bash
# Terraform state
terraform state list
terraform show -json > tf-state.json

# Drift detection
terraform plan -detailed-exitcode

# Module usage
grep -r "module " terraform/ --include="*.tf" | grep -v "^#" | sort | uniq -c | sort -rn

# Provider versions
grep -r "required_version\|required_providers" terraform/ --include="*.tf" -A 5
```

### Phase 2: CI/CD Pipeline Audit

#### Pipeline Inventory
```bash
# GitHub Actions
gh api repos/{owner}/{repo}/actions/workflows --jq '.workflows[] | {name: .name, state: .state, path: .path}'

# GitLab CI
curl --header "PRIVATE-TOKEN: $TOKEN" "https://gitlab.com/api/v4/projects/$PROJECT_ID/pipelines" | jq '.[] | {id: .id, status: .status, ref: .ref}'

# Jenkins
curl -u $USER:$TOKEN http://jenkins/api/json?tree=jobs[name,url,color,lastBuild[number,result,timestamp]]
```

#### Pipeline Health Metrics
```bash
# GitHub Actions metrics
gh run list --workflow=ci.yml --limit=50 --json conclusion,createdAt,headBranch,headSha | jq -r '.[] | "\(.conclusion)\t\(.createdAt)\t\(.headBranch)"' > pipeline-history.tsv

# Calculate metrics
# - Success rate
# - Average duration
# - Failure rate by type
# - MTTR (Mean Time To Recovery)
```

### Phase 3: Monitoring & Observability Audit

#### Metrics Coverage
```bash
# Prometheus targets
curl -s http://prometheus:9090/api/v1/targets | jq '.data.activeTargets[] | {job: .labels.job, instance: .labels.instance, health: .health}'

# Alert rules
curl -s http://prometheus:9090/api/v1/rules | jq '.data.groups[].rules[] | {name: .name, severity: .labels.severity, expr: .expr}'

# Grafana dashboards
curl -H "Authorization: Bearer $TOKEN" http://grafana:3000/api/search | jq '.[] | {title: .title, uid: .uid}'
```

#### Log Coverage
```bash
# Loki labels
curl -s http://loki:3100/loki/api/v1/label | jq '.data[]'

# Log volume by namespace
curl -s "http://loki:3100/loki/api/v1/query_range?query=sum%20by%20(namespace)%20(count_over_time({namespace%3D%22.*%22%5B24h%5D))&start=$(date -d '24 hours ago' +%s)&end=$(date +%s)&step=3600" | jq '.data.result[] | {namespace: .metric.namespace, volume: .values[-1][1]}'
```

### Phase 4: Security Posture

#### Supply Chain Security
```bash
# Image signing
cosign verify --key cosign.pub ghcr.io/org/app:latest

# SBOM
syft ghcr.io/org/app:latest -o spdx-json > sbom.json

# Vulnerability scan
trivy image --severity HIGH,CRITICAL ghcr.io/org/app:latest

# Dependency scan
trivy fs --scanners vuln /path/to/repo
```

#### Runtime Security
```bash
# Falco alerts
falco --list | grep -E "(Critical|High|Warning)"

# Kubernetes security
kubectl get psp,networkpolicies,rolebindings,clusterrolebindings --all-namespaces
```

### Phase 5: Cost Optimization

```bash
# AWS Cost Explorer
aws ce get-cost-and-usage --time-period Start=2026-07-01,End=2026-08-01 --granularity DAILY --metrics BlendedCost --group-by Type=DIMENSION,Key=SERVICE

# Kubernetes costs
kubectl cost --namespace all --format json > k8s-costs.json

# Rightsizing recommendations
kubectl top pods --all-namespaces --sort-by=memory | head -20
```

### Phase 6: Reporting
Generate:
1. `devops-infrastructure-report.md` - Infrastructure health
2. `devops-pipeline-report.md` - Pipeline performance
3. `devops-monitoring-report.md` - Observability coverage
4. `devops-security-report.md` - Security posture
5. `devops-cost-report.md` - Cost analysis
6. `devops-workflow-report.md` - Executive summary

## VALIDATION

- [ ] All clusters accessible
- [ ] All pipelines audited
- [ ] Monitoring coverage > 90%
- [ ] Security scan clean
- [ ] Cost trends analyzed

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| API rate limit | Exponential backoff |
| Auth failure | Refresh tokens |
| Cluster unreachable | Check VPN/bastion |

## COMPLETION CHECKLIST

- [ ] Infrastructure inventoried
- [ ] Pipelines audited
- [ ] Monitoring verified
- [ ] Security scanned
- [ ] Costs analyzed
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*