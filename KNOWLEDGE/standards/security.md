# Knowledge Base: Security Standards

**Version:** 1.0
**Category:** Standards
**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)

---

## SECURITY PRINCIPLES

### Defense in Depth
1. **Perimeter** - WAF, DDoS protection, rate limiting
2. **Network** - VPC, security groups, network policies
3. **Application** - Input validation, authentication, authorization
4. **Data** - Encryption at rest/in transit, classification
5. **Identity** - Zero trust, MFA, least privilege

### Zero Trust Principles
- Never trust, always verify
- Least privilege access
- Micro-segmentation
- Continuous verification
- Encrypt everything

---

## APPLICATION SECURITY

### OWASP Top 10 Prevention

#### A01: Broken Access Control
```typescript
// ✅ Server-side authorization
@UseGuards(RolesGuard)
@Roles('admin')
@Controller('admin')
export class AdminController { }

// ✅ Object-level authorization
@UseGuards(PermissionsGuard)
@RequirePermissions('user:delete')
async deleteUser(@Param('id') id: string) { }
```

#### A02: Cryptographic Failures
```typescript
// ✅ TLS everywhere
const tlsConfig = {
  minVersion: 'TLSv1.2',
  ciphers: 'ECDHE+AESGCM:ECDHE+CHACHA20',
  honorCipherOrder: true,
};

// ✅ Secrets management
const secret = process.env.JWT_SECRET; // Never hardcode
const hash = await bcrypt.hash(password, 12);

// ✅ Encryption at rest
const encrypted = crypto.encrypt(data, key);
```

#### A03: Injection
```typescript
// ✅ Parameterized queries
await db.query('SELECT * FROM users WHERE id = $1', [userId]);

// ✅ Input validation with Zod
const schema = z.object({
  email: z.string().email(),
  name: z.string().min(1).max(100),
});
```

#### A04: Insecure Design
- Threat modeling for new features
- Security requirements in design phase
- Defense in depth
- Fail-safe defaults

#### A05: Security Misconfiguration
```typescript
// ✅ Secure headers
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'"],
      styleSrc: ["'self'", "'unsafe-inline'"],
    },
  },
  hsts: { maxAge: 31536000, includeSubDomains: true },
}));
```

#### A06: Vulnerable Components
- Automated dependency scanning
- Dependabot/Renovate for updates
- SBOM generation (Syft)
- License compliance

#### A07: Authentication Failures
- MFA enforcement
- Strong password policies
- Account lockout
- Secure session management
- JWT short expiry + refresh tokens

#### A08: Software Integrity Failures
- CI/CD signing (cosign)
- SBOM generation
- Dependency verification
- Immutable artifacts

#### A09: Logging Failures
- Security event logging
- Audit trails
- Alerting on anomalies
- Log tamper-proofing

#### A10: SSRF
- URL validation
- Allowlist for outbound
- Block internal metadata
- No raw user input in requests

---

## INFRASTRUCTURE SECURITY

### Network Security
- VPC segmentation
- Security groups (least privilege)
- WAF rules
- DDoS protection
- TLS 1.2+ everywhere
- Certificate automation

### Container Security
```dockerfile
# ✅ Security-focused Dockerfile
FROM node:20-alpine AS builder
RUN corepack enable pnpm

FROM gcr.io/distroless/nodejs20-debian12:nonroot
USER nonroot:nonroot
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/dist ./dist
```

### Kubernetes Security
```yaml
# Pod Security Standards
apiVersion: policy/v1
kind: PodSecurityPolicy
metadata:
  name: restricted
spec:
  privileged: false
  allowPrivilegeEscalation: false
  requiredDropCapabilities:
    - ALL
  volumes:
    - 'configMap'
    - 'emptyDir'
    - 'projected'
    - 'secret'
    - 'downwardAPI'
    - 'persistentVolumeClaim'
```

### Secrets Management
- No secrets in code
- Vault/SealedSecrets
- Automated rotation
- Audit logging
- Emergency rotation procedure

---

## DATA PROTECTION

### Classification
| Level | Examples | Handling |
|-------|----------|----------|
| Public | Marketing, docs | No encryption |
| Internal | Internal docs | Encrypted at rest |
| Confidential | PII, credentials | Encrypted + access control |
| Restricted | Keys, secrets | HSM, rotation |

### Encryption
- **At rest**: AES-256-GCM
- **In transit**: TLS 1.3
- **Keys**: HSM/KMS, rotation 90 days
- **Passwords**: Argon2id (memory-hard)

---

## INCIDENT RESPONSE

### Phases
1. **Preparation**: Plan, tools, training
2. **Detection**: Alerting, monitoring
3. **Analysis**: Triage, scoping
4. **Containment**: Short/long term
5. **Eradication**: Root cause removal
6. **Recovery**: Restore, verify
7. **Lessons Learned**: Postmortem

### Response Team
| Role | Responsibility |
|------|----------------|
| Incident Commander | Coordinate response |
| Security Lead | Technical analysis |
| Communications | Internal/external comms |
| Legal/Compliance | Regulatory obligations |

---

## COMPLIANCE

### Standards
- SOC 2 Type II
- ISO 27001
- GDPR (EU)
- HIPAA (healthcare)
- PCI DSS (payments)

### Audit Requirements
- Annual penetration testing
- Quarterly vulnerability scans
- Annual third-party audit
- Continuous compliance monitoring

---

## SECURITY CHECKLIST

### Development
- [ ] Threat modeling for new features
- [ ] Security code review
- [ ] Dependency scanning
- [ ] Secret scanning
- [ ] SAST/DAST in CI/CD

### Deployment
- [ ] Image scanning
- [ ] IaC scanning
- [ ] Secrets not in images
- [ ] Runtime security

### Operations
- [ ] Vulnerability management
- [ ] Patch management
- [ ] Access reviews
- [ ] Audit logging
- [ ] Incident response drills

---

**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)