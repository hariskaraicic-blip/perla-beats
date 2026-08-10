# Docker Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** DOCKER
**Golden Baseline:** v1.0+

---

## PURPOSE

Standardized Docker workflow for building, testing, scanning, and publishing container images.

## INPUTS

- Dockerfile path
- Build context
- Target registry
- Build arguments

## OUTPUTS

- Built and tagged Docker image
- SBOM (Software Bill of Materials)
- Vulnerability scan report
- Signed image with provenance

## PREREQUISITES

- Docker 24+ with BuildKit enabled
- Buildx installed
- Registry credentials
- Cosign for signing
- Syft for SBOM
- Trivy/Grupe for scanning

## STEPS

### Phase 1: Pre-Build Validation

#### Dockerfile Linting
```bash
# Hadolint
hadolint Dockerfile

# Custom checks
# - No root user
# - No latest tags
# - Multi-stage build
# - Non-root user
# - Read-only filesystem
# - Health check present
```

#### Build Context Validation
```bash
# Check .dockerignore
cat .dockerignore

# Verify context size
docker build --no-cache --progress=plain . 2>&1 | grep "transferring context"
```

### Phase 2: Build Process

#### Multi-Stage Build with BuildKit
```dockerfile
# syntax = docker/dockerfile:1.7

# Build stage
FROM node:20-alpine AS builder
WORKDIR /app
RUN corepack enable pnpm
COPY package.json pnpm-lock.yaml ./
RUN --mount=type=cache,id=pnpm,target=/root/.local/share/pnpm/store \
    pnpm install --frozen-lockfile
COPY . .
RUN pnpm build

# Production stage - distroless
FROM gcr.io/distroless/nodejs20-debian12:nonroot
WORKDIR /app
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/package.json ./
USER nonroot:nonroot
EXPOSE 3000
CMD ["node", "dist/index.js"]
```

#### Build with Buildx
```bash
# Create builder
docker buildx create --name multiarch --use --bootstrap

# Build multi-arch
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  --tag ghcr.io/org/app:latest \
  --tag ghcr.io/org/app:v1.0.0 \
  --push \
  --cache-from type=gha \
  --cache-to type=gha,mode=max \
  --provenance=true \
  --sbom=true \
  .

# Build with secrets
docker buildx build \
  --secret id=npm_token,src=$HOME/.npmrc \
  --ssh default \
  .
```

### Phase 3: Post-Build Verification

#### Image Inspection
```bash
# Inspect image
docker image inspect ghcr.io/org/app:latest | jq '.[0].Config.Labels'

# Check layers
docker history ghcr.io/org/app:latest

# Check user
docker run --rm ghcr.io/org/app:latest whoami
```

#### Vulnerability Scanning
```bash
# Trivy scan
trivy image --severity HIGH,CRITICAL --exit-code 1 ghcr.io/org/app:latest

# Grype
grype ghcr.io/org/app:latest --fail-on high

# Docker Scout
docker scout cves ghcr.io/org/app:latest
```

#### SBOM Generation
```bash
# Syft
syft ghcr.io/org/app:latest -o spdx-json=sbom.spdx.json
syft ghcr.io/org/app:latest -o cyclonedx-json=sbom.cyclonedx.json

# Docker built-in
docker sbom ghcr.io/org/app:latest --format spdx-json > sbom.spdx.json
```

### Phase 4: Signing & Provenance

#### Cosign Signing
```bash
# Generate keys
cosign generate-key-pair

# Sign image
cosign sign --key cosign.key ghcr.io/org/app:latest

# Verify signature
cosign verify --key cosign.pub ghcr.io/org/app:latest

# Verify with keyless (OIDC)
cosign sign ghcr.io/org/app:latest
cosign verify ghcr.io/org/app:latest
```

#### Provenance Verification
```bash
# Verify SLSA provenance
cosign verify-attestation --type slsaprovenance --key cosign.pub ghcr.io/org/app:latest

# Check SLSA level
cosign verify-attestation --type slsaprovenance ghcr.io/org/app:latest | jq '.payload' | base64 -d | jq '.predicate.buildDefinition.buildType'
```

### Phase 5: Registry Operations

#### Tagging Strategy
```bash
# Semantic versioning
docker tag ghcr.io/org/app:latest ghcr.io/org/app:v1.0.0
docker tag ghcr.io/org/app:latest ghcr.io/org/app:v1.0

# Git-based tags
docker tag ghcr.io/org/app:latest ghcr.io/org/app:sha-$(git rev-parse --short HEAD)
docker tag ghcr.io/org/app:latest ghcr.io/org/app:branch-$(git branch --show-current | sed 's/\//-/g')

# Push all tags
docker push ghcr.io/org/app --all-tags
```

#### Registry Cleanup
```bash
# Delete old tags (keep last 10)
skopeo delete docker://ghcr.io/org/app:old-tag

# Or use registry API
curl -X DELETE "https://ghcr.io/v2/org/app/manifests/sha256:..."
```

### Phase 5: Runtime Verification

#### Container Runtime Security
```bash
# Run as non-root
docker run --rm ghcr.io/org/app:latest id

# Check capabilities
docker run --rm --cap-drop ALL ghcr.io/org/app:latest capsh --print

# Read-only filesystem
docker run --rm --read-only ghcr.io/org/app:latest touch /test 2>&1 || echo "Read-only enforced"

# No new privileges
docker run --rm --security-opt no-new-privileges:true ghcr.io/org/app:latest
```

#### Health Checks
```bash
# Start container
docker run -d --name test-app -p 3000:3000 ghcr.io/org/app:latest

# Wait for health
timeout 60 bash -c 'until curl -f http://localhost:3000/health; do sleep 1; done'

# Check logs
docker logs test-app

# Cleanup
docker stop test-app && docker rm test-app
```

## VALIDATION

- [ ] Dockerfile passes hadolint
- [ ] Multi-arch build succeeds
- [ ] Vulnerability scan passes
- [ ] SBOM generated
- [ ] Image signed
- [ ] Provenance verified
- [ ] Runtime security verified
- [ ] Health check passes

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Build failure | Check Dockerfile syntax, dependencies |
| Scan failure | Fix vulnerabilities, rebuild |
| Sign failure | Check cosign keys, permissions |
| Push failure | Check registry auth, quota |

## COMPLETION CHECKLIST

- [ ] Dockerfile validated
- [ ] Multi-arch image built
- [ ] Vulnerability scan clean
- [ ] SBOM generated
- [ ] Image signed
- [ ] Provenance generated
- [ ] Image pushed to registry
- [ ] Runtime verified

---

*Workflow v1.0 | Baseline: v1.0+*