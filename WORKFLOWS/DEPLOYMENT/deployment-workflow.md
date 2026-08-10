# Deployment Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** DEPLOYMENT
**Golden Baseline:** v1.0+

---

## PURPOSE

Standardized deployment workflow for applications across environments.

## INPUTS

- Application artifact (Docker image, build artifact, serverless package)
- Target environment (staging, production)
- Configuration (secrets, config maps, feature flags)

## OUTPUTS

- `deployment-manifest.yaml` - Kubernetes/Deployment manifest
-agent-2
## PREREQUISITES

- Kubernetes cluster access (kubectl)
- Container registry access
- Secrets management (Vault, SealedSecrets, AWS Secrets Manager)
- CI/CD pipeline (GitHub Actions, GitLab CI, Jenkins)

## STEPS

### Phase 1: Pre-Deployment Validation

#### Artifact Verification
```bash
# Verify Docker image
docker pull $IMAGE:$TAG
docker image inspect $IMAGE:$TAG | jq '.[0].Config.Labels'

# Verify SBOM
syft $IMAGE:$TAG -o spdx-json > sbom.json

# Verify signatures
cosign verify --key cosign.pub $IMAGE:$TAG

# Vulnerability scan
trivy image --severity HIGH,CRITICAL --exit-code 1 $IMAGE:$TAG
```

#### Configuration Validation
```bash
# Validate Kubernetes manifests
kubectl apply --dry-run=client -f k8s/

# Validate Helm chart
helm template release ./helm-chart --namespace staging --dry-run

# Validate Terraform
terraform plan -var-file=staging.tfvars
```

#### Pre-Deployment Checks
```bash
# Check cluster health
kubectl get nodes
kubectl get pods --all-namespaces | grep -E "(Error|CrashLoop|Pending)"

# Check resource quotas
kubectl get quota -n staging

# Check secrets exist
kubectl get secrets -n staging | grep -E "app-secrets|db-secrets|redis-secrets"

# Verify DNS
dig +short staging.example.com
```

### Phase 2: Deployment Strategies

#### Blue-Green Deployment
```bash
# Create green environment
kubectl apply -f k8s/green-deployment.yaml -n staging

# Wait for readiness
kubectl rollout status deployment/app-green -n staging --timeout=300s

# Run smoke tests
./scripts/smoke-tests.sh https://green.staging.example.com

# Switch traffic
kubectl patch service app -n staging -p '{"spec":{"selector":{"version":"green"}}}'

# Monitor
kubectl logs -f deployment/app-green -n staging

# Rollback if needed
kubectl patch service app -n staging -p '{"spec":{"selector":{"version":"blue"}}}'
```

#### Canary Deployment
```yaml
# canary-deployment.yaml
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: app
spec:
  replicas: 10
  strategy:
    canary:
      steps:
        - setWeight: 10
        - pause: {duration: 5m}
        - setWeight: 30
        - pause: {duration: 10m}
        - setWeight: 50
        - pause: {duration: 10m}
        - setWeight: 100
      canaryMetadata:
        labels:
          role: canary
      stableMetadata:
        labels:
          role: stable
      analysis:
        templates:
          - templateName: success-rate
        args:
          - name: service-name
            value: app-canary
      analysis:
        templates:
          - templateName: latency
        args:
          - name: service-name
            value: app-canary
```

#### Rolling Update
```bash
# Standard rolling update
kubectl set image deployment/app app=$IMAGE:$TAG -n staging
kubectl rollout status deployment/app -n staging --timeout=300s

# Rollback if needed
kubectl rollout undo deployment/app -n staging
```

### Phase 3: Post-Deployment Verification

#### Health Checks
```bash
# Health endpoint
curl -f https://staging.example.com/health || exit 1

# Readiness
curl -f https://staging.example.com/ready || exit 1

# Smoke tests
./scripts/smoke-tests.sh https://staging.example.com
```

#### Monitoring Verification
```bash
# Check logs
kubectl logs -l app=app -n staging --tail=100 | grep -i error

# Check metrics
curl -s https://staging.example.com/metrics | grep http_requests_total

# Check alerts
kubectl get alerts -n monitoring | grep app
```

### Phase 4: Rollback Procedures

#### Automated Rollback
```bash
# Argo Rollouts automated rollback
kubectl argo rollouts abort rollout/app -n staging

# Manual rollback
kubectl rollout undo deployment/app -n staging

# Database rollback (if migrations)
kubectl exec -it deploy/db -n staging -- pg_restore -d app /backup/pre-deploy.dump
```

### Phase 5: Post-Deployment Tasks

#### Cache Invalidation
```bash
# CDN purge
curl -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/purge_cache" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  --data '{"purge_everything":true}'

# Redis cache clear
kubectl exec -it redis-master -n staging -- redis-cli FLUSHALL
```

#### Database Migrations
```bash
# Run migrations
kubectl exec -it deploy/app -n staging -- npm run migrate

# Verify migration
kubectl exec -it deploy/db -n staging -- psql -c "SELECT * FROM schema_migrations ORDER BY version DESC LIMIT 1;"
```

### Phase 6: Reporting

#### Deployment Record
```bash
# Record deployment
cat <<EOF > deployment-record.json
{
  "deployment_id": "$(uuidgen)",
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "environment": "staging",
  "image": "$IMAGE:$TAG",
  "commit": "$(git rev-parse HEAD)",
  "deployed_by": "$(whoami)",
  "status": "success",
  "duration_seconds": $SECONDS
}
EOF
```

## VALIDATION

- [ ] Pre-deployment checks pass
- [ ] Deployment completes without errors
- [ ] Health checks pass
- [ ] Smoke tests pass
- [ ] Monitoring alerts clear
- [ ] Rollback tested

## FAILURE HANDLING

| Scenario | Action |
|----------|--------|
| Health check fails | Automatic rollback |
| Smoke test fails | Manual investigation, rollback if needed |
| Database migration fails | Restore from backup |
| Resource exhaustion | Scale up, then investigate |

## COMPLETION CHECKLIST

- [ ] Pre-deployment validation passed
- [ ] Deployment successful
- [ ] Post-deployment verification passed
- [ ] Monitoring verified
- [ ] Rollback plan documented
- [ ] Deployment record created

---

*Workflow v1.0 | Baseline: v1.0+*