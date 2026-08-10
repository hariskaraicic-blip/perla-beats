# Knowledge Base: Performance Standards

**Version:** 1.0
**Category:** Standards
**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)

---

## PERFORMANCE PRINCIPLES

### Core Web Vitals Targets
| Metric | Good | Needs Improvement | Poor |
|--------|------|-------------------|------|
| LCP | ≤ 2.5s | 2.5s - 4.0s | > 4.0s |
| INP | ≤ 200ms | 200ms - 500ms | > 500ms |
| CLS | ≤ 0.1 | 0.1 - 0.25 | > 0.25 |
| TTFB | ≤ 800ms | 800ms - 1.8s | > 1.8s |
| FCP | ≤ 1.8s | 1.8s - 3.0s | > 3.0s |

### Performance Budgets
```json
{
  "budgets": [
    { "type": "bundle", "name": "main", "maximumWarning": "170kb", "maximumError": "250kb" },
    { "type": "bundle", "name": "vendor", "maximumWarning": "200kb", "maximumError": "300kb" },
    { "type": "total", "maximumWarning": "500kb", "maximumError": "1mb" },
    { "type": "resource-count", "maximumWarning": 50, "maximumError": 80 },
    { "type": "timing", "name": "LCP", "maximumWarning": "2000ms", "maximumError": "2500ms" },
    { "type": "timing", "name": "FID", "maximumWarning": "100ms", "maximumError": "200ms" },
    { "type": "timing", "name": "CLS", "maximumWarning": "0.05", "maximumError": "0.1" }
  ]
}
```

---

## FRONTEND PERFORMANCE

### Bundle Optimization
```typescript
// Code splitting
const HeavyComponent = lazy(() => import('./HeavyComponent'));

// Tree shaking - use ESM imports
import { debounce } from 'lodash-es'; // not 'lodash'

// Dynamic imports for routes
const routes = [
  { path: '/dashboard', element: lazy(() => import('./Dashboard')) },
];
```

### Asset Optimization
```typescript
// Images
<img 
  src="/hero.webp" 
  alt="Hero" 
  width="1200" 
  height="600"
  loading="eager"
  fetchpriority="high"
/>

// Fonts
<link rel="preconnect" href="https://fonts.googleapis.com" crossorigin>
<link rel="preload" as="font" href="/fonts/inter.woff2" type="font/woff2" crossorigin>
```

### Caching Strategy
```typescript
// Service Worker (Workbox)
self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request).then(cached => {
      const network = fetch(event.request).then(response => {
        caches.open('dynamic').then(cache => cache.put(event.request, response.clone()));
        return response;
      });
      return cached || network;
    })
  );
});

// HTTP Headers
// Cache-Control: public, max-age=31536000, immutable (static assets)
// Cache-Control: public, max-age=3600, stale-while-revalidate=86400 (API)
// Cache-Control: no-store, private (auth pages)
```

---

## BACKEND PERFORMANCE

### Database Optimization
```sql
-- Indexes
CREATE INDEX CONCURRENTLY idx_users_email ON users(email);
CREATE INDEX CONCURRENTLY idx_orders_user_id_created ON orders(user_id, created_at DESC);

-- Partitioning (large tables)
CREATE TABLE orders_2024 PARTITION OF orders FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');

-- Materialized views
CREATE MATERIALIZED VIEW user_stats AS
SELECT user_id, count(*) as order_count, sum(total) as total_spent
FROM orders GROUP BY user_id;

-- Connection pooling (PgBouncer)
pool_mode = transaction
max_client_conn = 100
default_pool_size = 20
```

### Query Optimization
```sql
-- Avoid N+1
-- ❌ Bad
const users = await getUsers();
for (const user of users) {
  const orders = await getOrders(user.id); // N+1 queries
}

-- ✅ Good: eager loading
const users = await getUsersWithOrders(); // Single query with JOIN

-- Pagination
SELECT * FROM users ORDER BY created_at DESC LIMIT 20 OFFSET 0;

-- Cursor-based pagination (better for large datasets)
SELECT * FROM users WHERE id > $lastId ORDER BY id LIMIT 20;
```

### Caching Strategy
```typescript
// Redis caching
async function getUser(userId: string): Promise<User> {
  const cached = await redis.get(`user:${userId}`);
  if (cached) return JSON.parse(cached);
  
  const user = await db.getUser(userId);
  await redis.setex(`user:${userId}`, 300, JSON.stringify(user));
  return user;
}

// Cache invalidation
async function updateUser(userId: string, data: Partial<User>) {
  const user = await db.updateUser(userId, data);
  await redis.del(`user:${userId}`);
  await redis.del(`user:profile:${userId}`);
  return user;
}

// Cache tags for bulk invalidation
await redis.sadd('cache:tag:users', `user:${userId}`);
await redis.sadd('cache:tag:users', `user:profile:${userId}`);
// Invalidate all user caches
const keys = await redis.smembers('cache:tag:users');
await redis.del(...keys);
```

---

## DATABASE PERFORMANCE

### Connection Pooling
```typescript
// Prisma
const prisma = new PrismaClient({
  datasources: { db: { url: process.env.DATABASE_URL } },
});

// Connection pool (PgBouncer recommended for production)
// PgBouncer config:
pool_mode = transaction
max_client_conn = 100
default_pool_size = 20
reserve_pool_size = 5
```

### Monitoring Queries
```sql
-- Slow queries
SELECT query, calls, total_exec_time, mean_exec_time, rows
FROM pg_stat_statements
ORDER BY mean_exec_time DESC LIMIT 20;

-- Index usage
SELECT schemaname, tablename, indexname, idx_scan, idx_tup_read, idx_tup_fetch
FROM pg_stat_user_indexes
ORDER BY idx_scan ASC;

-- Table bloat
SELECT schemaname, tablename, 
  pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as total_size,
  pg_size_pretty(pg_relation_size(schemaname||'.'||tablename)) as table_size
FROM pg_tables
WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

---

## NETWORK PERFORMANCE

### HTTP Optimization
```nginx
# Nginx config
gzip on;
gzip_vary on;
gzip_min_length 1024;
gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;

# HTTP/2
listen 443 ssl http2;

# Cache headers
location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}

# Preload hints
add_header Link "<https://fonts.googleapis.com>; rel=preconnect; crossorigin";
add_header Link "<https://api.example.com>; rel=preconnect";
```

### Resource Hints
```html
<link rel="preconnect" href="https://fonts.googleapis.com" crossorigin>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="dns-prefetch" href="https://api.example.com">
<link rel="prefetch" href="/dashboard" as="document">
<link rel="preload" as="font" href="/fonts/inter.woff2" type="font/woff2" crossorigin>
```

---

## MONITORING & ALERTING

### Key Metrics
```typescript
// RED Metrics (Request, Error, Duration)
const metrics = {
  // Rate
  http_requests_total: Counter,
  
  // Errors
  http_errors_total: Counter,
  
  // Duration
  http_request_duration_seconds: Histogram,
  
  // Custom
  db_query_duration_seconds: Histogram,
  cache_hit_ratio: Gauge,
  active_connections: Gauge,
};

// SLO Targets
const SLOs = {
  availability: 99.9%,     // 43.2 min downtime/month
  latency_p99: 500,        // ms
  error_rate: 0.001,       // 0.1%
  throughput: 1000,        // req/s
};
```

### Alerting Rules
```yaml
# Prometheus alerts
groups:
- name: performance
  rules:
  - alert: HighLatency
    expr: histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m])) > 500
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "High latency on {{ $labels.job }}"
      
  - alert: HighErrorRate
    expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.01
    for: 2m
    labels:
      severity: critical
    annotations:
      summary: "High error rate on {{ $labels.job }}"
      
  - alert: HighLatencyP99
    expr: histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m])) > 1000
    for: 5m
    labels:
      severity: critical
```

---

## VALIDATION CHECKLIST

- [ ] Core Web Vitals meeting targets
- [ ] Bundle size within budget
- [ ] Lighthouse score > 90
- [ ] API p99 < 500ms
- [ ] Database queries optimized
- [ ] Caching strategy implemented
- [ ] Monitoring/alerting configured
- [ ] Load testing passing

---

**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)