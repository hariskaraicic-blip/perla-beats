# Knowledge Base: Architecture Standards

**Version:** 1.0
**Category:** Standards
**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)

---

## ARCHITECTURE PRINCIPLES

### SOLID Principles

#### Single Responsibility Principle (SRP)
- A class/module should have one reason to change
- Each module should have one responsibility
- Split large classes into focused modules

#### Open/Closed Principle (OCP)
- Open for extension, closed for modification
- Use interfaces/abstractions for extension points
- Plugin/strategy patterns for variation

#### Liskov Substitution Principle (LSP)
- Subtypes must be substitutable for base types
- Preconditions cannot be strengthened
- Postconditions cannot be weakened

#### Interface Segregation Principle (ISP)
- Many specific interfaces > one general interface
- Clients shouldn't depend on unused methods
- Small, focused interfaces

#### Dependency Inversion Principle (DIP)
- Depend on abstractions, not concretions
- High-level modules shouldn't depend on low-level
- Use dependency injection

---

## ARCHITECTURAL PATTERNS

### Layered Architecture
```
Presentation Layer (UI, API)
    ↓
Application Layer (Use Cases, Services)
    ↓
Domain Layer (Entities, Business Logic)
    ↓
Infrastructure Layer (DB, External APIs, Files)
```

### Clean Architecture
```
Entities (Enterprise Business Rules)
    ↓
Use Cases (Application Business Rules)
    ↓
Interface Adapters (Controllers, Presenters, Gateways)
    ↓
Frameworks & Drivers (Web, DB, UI, External)
```

### Domain-Driven Design (DDD)
- **Entities**: Identity + continuity
- **Value Objects**: Immutable, no identity
- **Aggregates**: Consistency boundaries
- **Repositories**: Data access abstraction
- **Domain Services**: Cross-entity logic
- **Domain Events**: Decoupled communication

### Microservices vs Monolith
| Aspect | Monolith | Microservices |
|--------|----------|---------------|
| Deployment | Single unit | Independent |
| Scaling | Vertical | Horizontal per service |
| Team autonomy | Limited | High |
| Complexity | Lower | Higher |
| Debugging | Easier | Distributed tracing |

---

## DESIGN PATTERNS

### Creational
| Pattern | Use Case |
|---------|----------|
| Factory | Object creation logic |
| Builder | Complex object construction |
| Singleton | Single instance (rare) |
| Prototype | Cloning expensive objects |

### Structural
| Pattern | Use Case |
|---------|----------|
| Adapter | Interface compatibility |
| Decorator | Add behavior dynamically |
| Facade | Simplified interface |
| Proxy | Access control, lazy loading |

### Behavioral
| Pattern | Use Case |
|---------|----------|
| Observer | Event-driven communication |
| Strategy | Algorithm interchangeability |
| Command | Encapsulate requests |
| State | State-dependent behavior |
| Template Method | Algorithm skeleton |

---

## DATA ARCHITECTURE

### Database Patterns
| Pattern | Use Case |
|---------|----------|
| Active Record | Simple CRUD, Rails/Django |
| Data Mapper | Complex domain, testability |
| Repository | Data access abstraction |
| Unit of Work | Transaction management |
| CQRS | Read/write separation |
| Event Sourcing | Audit trail, temporal queries |

### Data Consistency
| Pattern | Consistency | Use Case |
|---------|-------------|----------|
| ACID | Strong | Financial, inventory |
| Eventual | Eventual | Analytics, notifications |
| Saga | Eventual | Distributed transactions |
| Event Sourcing | Eventual | Audit, temporal queries |

---

## API DESIGN

### REST Principles
- Resource-oriented URLs
- HTTP methods for actions
- Status codes for outcomes
- HATEOAS for discoverability
- Versioning in URL/header

### GraphQL vs REST
| Aspect | REST | GraphQL |
|--------|------|---------|
| Over-fetching | Common | Avoided |
| Under-fetching | Common | Avoided |
| Caching | HTTP caching | Client-side |
| Learning curve | Lower | Higher |
| Real-time | WebSockets | Subscriptions |

### API Versioning
- URL: `/api/v1/users`
- Header: `Accept: application/vnd.api.v1+json`
- Query: `?version=1`
- Deprecation policy: 12 months notice

---

## SECURITY ARCHITECTURE

### Defense in Depth
1. **Perimeter**: WAF, DDoS protection
2. **Network**: VPC, security groups, NACLs
3. **Application**: Input validation, authz
4. **Data**: Encryption, classification
5. **Identity**: Zero trust, MFA, RBAC

### Zero Trust Principles
- Never trust, always verify
- Least privilege access
- Micro-segmentation
- Continuous verification
- Encrypt everything

---

## OBSERVABILITY

### Three Pillars
| Pillar | Tools | Metrics |
|--------|-------|---------|
| Metrics | Prometheus, Grafana | RED, USE |
| Logs | Loki, ELK, Datadog | Structured, correlated |
| Traces | Jaeger, Zipkin, Tempo | Distributed tracing |

### Key Metrics (RED)
- **Rate**: Requests per second
- **Errors**: Error rate %
- **Duration**: Latency percentiles

### USE Method (Resources)
- **Utilization**: % capacity used
- **Saturation**: Queue depth
- **Errors**: Error count

---

## DEPLOYMENT ARCHITECTURE

### Environments
| Environment | Purpose | Data | Access |
|-------------|---------|------|--------|
| Development | Local dev | Synthetic | Team |
| Staging | Integration test | Anonymized prod-like | Team + QA |
| Production | Live | Real | Restricted |

### Deployment Strategies
| Strategy | Downtime | Risk | Rollback |
|----------|----------|------|----------|
| Blue-Green | Zero | Low | Instant |
| Canary | Zero | Low | Fast |
| Rolling | Minimal | Medium | Medium |
| Recreate | Yes | High | Slow |

---

## CLOUD ARCHITECTURE

### AWS Well-Architected Pillars
1. **Operational Excellence** - Run & monitor
2. **Security** - Protect data & systems
3. **Reliability** - Recover from failures
4. **Performance Efficiency** - Use resources efficiently
5. **Cost Optimization** - Avoid unnecessary costs
6. **Sustainability** - Minimize environmental impact

### Serverless vs Containers
| Aspect | Serverless | Containers |
|--------|------------|------------|
| Scaling | Automatic | Manual/HPA |
| Cold starts | Yes | No |
| Max duration | Limited | Unlimited |
| Vendor lock-in | High | Low |
| Cost (sporadic) | Lower | Higher |

---

## DATA ARCHITECTURE

### Data Lake vs Warehouse
| Aspect | Data Lake | Data Warehouse |
|--------|-----------|----------------|
| Structure | Schema-on-read | Schema-on-write |
| Data types | Raw, any format | Structured |
| Users | Data scientists | Analysts |
| Cost | Lower | Higher |

### Data Mesh Principles
1. Domain-oriented ownership
2. Data as a product
3. Self-serve infrastructure
4. Federated governance

---

## DISASTER RECOVERY

### RPO/RTO Targets
| Tier | RPO | RTO | Example |
|------|-----|-----|---------|
| Tier 1 | < 1 min | < 15 min | Payment processing |
| Tier 2 | < 1 hour | < 4 hours | User management |
| Tier 3 | < 24 hours | < 24 hours | Analytics |

### Backup Strategy
- **3-2-1 Rule**: 3 copies, 2 media, 1 offsite
- Test restores monthly
- Document recovery procedures
- Automate backup verification

---

## COST OPTIMIZATION

### Rightsizing
- Monitor utilization
- Right-size instances
- Use spot/preemptible for batch
- Auto-scaling policies

### FinOps
- Tag all resources
- Allocate costs to teams
- Budget alerts
- Regular reviews

---

**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)