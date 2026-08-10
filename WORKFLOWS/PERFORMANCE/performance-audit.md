# Performance Audit Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** PERFORMANCE
**Golden Baseline:** v1.0+

---

## PURPOSE

Comprehensive performance audit for web applications, APIs, and infrastructure.

## INPUTS

- Target URLs or API endpoints
- Performance budgets
- Load testing scenarios
- Monitoring access

## OUTPUTS

- `performance-web-report.md` - Web performance findings
- `performance-api-report.md` - API performance findings
- `performance-infrastructure-report.md` - Infrastructure performance
- `performance-budget-report.md` - Budget compliance
- `performance-audit-report.md` - Executive summary

## PREREQUISITES

- Lighthouse CLI
- k6 or Artillery for load testing
- Chrome DevTools Protocol access
- Prometheus/Grafana access
- Database query access

## STEPS

### Phase 1: Web Performance Audit

#### Core Web Vitals Measurement
```bash
# Lighthouse CI
npx lighthouse-ci --config=lighthouse-config.js --url=https://example.com

# Lighthouse config
# lighthouse-config.js
module.exports = {
  ci: {
    collect: {
      numberOfRuns: 5,
      url: [
        'https://example.com',
        'https://example.com/products',
        'https://example.com/blog',
        'https://example.com/checkout'
      ],
    },
    assert: {
      assertions: {
        'categories:performance': ['error', {minScore: 0.9}],
        'categories:accessibility': ['error', {minScore: 0.9}],
        'categories:best-practices': ['error', {minScore: 0.9}],
        'categories:seo': ['error', {minScore: 0.9}],
        'first-contentful-paint': ['error', {maxNumericValue: 1800}],
        'largest-contentful-paint': ['error', {maxNumericValue: 2500}],
        'interactive': ['error', {maxNumericValue: 3000}],
        'cumulative-layout-shift': ['error', {maxNumericValue: 0.1}],
        'total-blocking-time': ['error', {maxNumericValue: 200}],
      },
    },
  },
}
```

#### Resource Analysis
```bash
# Resource timing analysis
node analyze-resources.js --url https://example.com --output resource-analysis.json
```

```javascript
// analyze-resources.js
const puppeteer = require('puppeteer');

async function analyzeResources(url) {
  const browser = await puppeteer.launch();
  const page = await browser.newPage();
  
  const resources = [];
  page.on('response', response => {
    resources.push({
      url: response.url(),
      status: response.status(),
      headers: response.headers(),
      timing: response.timing(),
      resourceType: response.resourceType(),
    });
  });
  
  await page.goto(url, { waitUntil: 'networkidle0' });
  await browser.close();
  
  // Analyze
  const analysis = {
    totalResources: resources.length,
    totalSize: resources.reduce((sum, r) => sum + (r.headers['content-length'] || 0), 0),
    byType: {},
    largestResources: resources
      .sort((a, b) => (b.headers['content-length'] || 0) - (a.headers['content-length'] || 0))
      .slice(0, 20),
    slowestResources: resources
      .filter(r => r.timing)
      .sort((a, b) => (b.timing.responseEnd - b.timing.requestStart) - (a.timing.responseEnd - a.timing.requestStart))
      .slice(0, 20),
    uncompressed: resources.filter(r => !r.headers['content-encoding']),
    noCache: resources.filter(r => !r.headers['cache-control']),
  };
  
  return analysis;
}
```

#### JavaScript Performance
```bash
# Main thread blocking analysis
node analyze-js.js --url https://example.com --output js-analysis.json
```

```javascript
// analyze-js.js
const puppeteer = require('puppeteer');

async function analyzeJS(url) {
  const browser = await puppeteer.launch();
  const page = await browser.newPage();
  
  await page.goto(url, { waitUntil: 'networkidle0' });
  
  // Get main thread tasks
  const tasks = await page.evaluate(() => {
    return JSON.parse(JSON.stringify(performance.getEntriesByType('longtask')));
  });
  
  // Get script execution times
  const scripts = await page.evaluate(() => {
    return Array.from(document.querySelectorAll('script')).map(s => ({
      src: s.src || 'inline',
      async: s.async,
      defer: s.defer,
      type: s.type,
    }));
  });
  
  await browser.close();
  
  return { longTasks: tasks, scripts };
}
```

### Phase 2: API Performance Audit

#### Endpoint Latency Testing
```bash
# k6 load test
k6 run --vus 50 --duration 5m api-load-test.js

# k6 script
// api-load-test.js
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '2m', target: 100 },
    { duration: '5m', target: 100 },
    { duration: '2m', target: 200 },
    { duration: '5m', target: 200 },
    { duration: '2m', target: 0 },
  },
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function() {
  const endpoints = [
    '/api/health',
    '/api/users',
    '/api/products',
    '/api/orders',
  ];
  
  for (const endpoint of endpoints) {
    const res = http.get(`https://api.example.com${endpoint}`);
    check(res, {
      'status 200': (r) => r.status === 200,
      'latency < 500ms': (r) => r.timings.duration < 500,
    });
    sleep(1);
  }
}
```

#### Database Query Performance
```sql
-- Slow query analysis (PostgreSQL)
SELECT 
  query,
  calls,
  total_exec_time,
  mean_exec_time,
  rows,
  100.0 * shared_blks_hit / nullif(shared_blks_hit + shared_blks_read, 0) AS hit_percent
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 20;

-- Missing indexes
SELECT 
  schemaname,
  tablename,
  seq_scan,
  seq_tup_read,
  idx_scan,
  n_live_tup
FROM pg_stat_user_tables
WHERE seq_scan > idx_scan
  AND n_live_tup > 10000
ORDER BY seq_tup_read DESC;
```

### Phase 3: Infrastructure Performance

#### Server Resource Analysis
```bash
# Node exporter metrics
curl -s http://node-exporter:9100/metrics | grep -E "(cpu|memory|disk|network)"

# Kubernetes resource usage
kubectl top nodes
kubectl top pods --all-namespaces --sort-by=memory | head -20

# Container resource limits
kubectl get pods --all-namespaces -o json | jq '.items[] | {pod: .metadata.name, namespace: .metadata.namespace, limits: .spec.containers[].resources.limits, requests: .spec.containers[].resources.requests}'
```

#### Database Performance
```sql
-- Connection pool utilization
SELECT 
  count(*) as active_connections,
  max_connections,
  round(100 * count(*) / max_connections, 2) as utilization_pct
FROM pg_stat_activity, pg_settings
WHERE name = 'max_connections';

-- Lock contention
SELECT 
  pid,
  usename,
  query,
  state,
  wait_event_type,
  wait_event,
  now() - query_start as duration
FROM pg_stat_activity
WHERE state = 'active'
  AND wait_event IS NOT NULL
  AND query_start < now() - interval '5 seconds';
```

### Phase 4: Network Performance

#### CDN Performance
```bash
# CDN cache hit ratio
curl -s "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/analytics/overview?since=86400" \
  -H "Authorization: Bearer $TOKEN" | jq '.result.cacheHitRatio'

# Edge response times
curl -w "@curl-format.txt" -o /dev/null -s "https://cdn.example.com/asset.js"
```

```text
# curl-format.txt
time_namelookup:  %{time_namelookup}\n
time_connect:     %{time_connect}\n
time_appconnect:  %{time_appconnect}\n
time_pretransfer: %{time_pretransfer}\n
time_redirect:    %{time_redirect}\n
time_starttransfer: %{time_starttransfer}\n
time_total:       %{time_total}\n
```

### Phase 5: Budget Compliance

#### Performance Budgets
```json
{
  "budgets": [
    {
      "type": "bundle",
      "name": "main",
      "maximumWarning": "170kb",
      "maximumError": "250kb"
    },
    {
      "type": "bundle",
      "name": "vendor",
      "maximumWarning": "200kb",
      "maximumError": "300kb"
    },
    {
      "type": "total",
      "maximumWarning": "500kb",
      "maximumError": "1mb"
    },
    {
      "type": "resource-count",
      "maximumWarning": 50,
      "maximumError": 80
    },
    {
      "type": "timing",
      "name": "LCP",
      "maximumWarning": "2000ms",
      "maximumError": "2500ms"
    },
    {
      "type": "timing",
      "name": "FID",
      "maximumWarning": "100ms",
      "maximumError": "200ms"
    },
    {
      "type": "timing",
      "name": "CLS",
      "maximumWarning": "0.05",
      "maximumError": "0.1"
    }
  ]
}
```

### Phase 6: Reporting
Generate:
1. `performance-web-report.md` - Web performance findings
2. `performance-api-report.md` - API performance findings
3. `performance-infrastructure-report.md` - Infrastructure findings
4. `performance-budget-report.md` - Budget compliance
5. `performance-audit-report.md` - Executive summary

## VALIDATION

- [ ] Core Web Vitals measured
- [ ] Lighthouse score > 90
- [ ] API p95 < 500ms
- [ ] Database queries optimized
- [ ] Budget compliance checked
- [ ] Reports generated

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Lighthouse timeout | Increase timeout, reduce runs |
| k6 OOM | Reduce VUs, increase memory |
| Crawler blocked | Use headless browser with stealth |

## COMPLETION CHECKLIST

- [ ] Web performance audited
- [ ] API performance tested
- [ ] Infrastructure analyzed
- [ ] Budgets validated
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*