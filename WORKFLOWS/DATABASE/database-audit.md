# Database Audit Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** DATABASE
**Golden Baseline:** v1.0+

---

## PURPOSE

Comprehensive database audit for schema, performance, security, and data quality.

## INPUTS

- Database connection strings
- Database types (PostgreSQL, MySQL, SQLite, MongoDB, Redis)
- Access credentials

## OUTPUTS

- `database-schema-report.md` - Schema documentation
- `database-performance-report.md` - Performance analysis
- `database-security-report.md` - Security assessment
- `database-quality-report.md` - Data quality metrics
- `database-audit-report.md` - Executive summary

## PREREQUISITES

- Database client tools (psql, mysql, mongosh, redis-cli)
- Schema inspection tools (pg_dump, mysqldump, mongodump)
- Query analysis tools (EXPLAIN, pg_stat_statements, pt-query-digest)
- Read access to databases

## STEPS

### Phase 1: Schema Discovery
```sql
-- PostgreSQL: Get all tables with sizes
SELECT 
  schemaname,
  tablename,
  pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size,
  pg_total_relation_size(schemaname||'.'||tablename) as size_bytes
FROM pg_tables
WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
ORDER BY size_bytes DESC;

-- Column details
SELECT 
  table_schema,
  table_name,
  column_name,
  data_type,
  character_maximum_length,
  is_nullable,
  column_default
FROM information_schema.columns
WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY table_schema, table_name, ordinal_position;

-- Indexes
SELECT 
  schemaname,
  tablename,
  indexname,
  indexdef
FROM pg_indexes
WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
ORDER BY schemaname, tablename;

-- Foreign keys
SELECT
  tc.table_schema,
  tc.table_name,
  kcu.column_name,
  ccu.table_schema AS foreign_table_schema,
  ccu.table_name AS foreign_table_name,
  ccu.column_name AS foreign_column_name
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu
  ON tc.constraint_name = kcu.constraint_name
JOIN information_schema.constraint_column_usage ccu
  ON ccu.constraint_name = tc.constraint_name
WHERE tc.constraint_type = 'FOREIGN KEY'
  AND tc.table_schema NOT IN ('pg_catalog', 'information_schema');
```

### Phase 2: Performance Analysis
```sql
-- Table bloat (PostgreSQL)
SELECT 
  schemaname,
  tablename,
  pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as total_size,
  pg_size_pretty(pg_relation_size(schemaname||'.'||tablename)) as table_size,
  pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename) - pg_relation_size(schemaname||'.'||tablename)) as bloat_size,
  ROUND(100 * (pg_total_relation_size(schemaname||'.'||tablename) - pg_relation_size(schemaname||'.'||tablename)) / NULLIF(pg_total_relation_size(schemaname||'.'||tablename), 0), 2) as bloat_pct
FROM pg_tables
WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
ORDER BY bloat_pct DESC;

-- Index usage
SELECT 
  schemaname,
  tablename,
  indexname,
  idx_scan,
  idx_tup_read,
  idx_tup_fetch,
  pg_size_pretty(pg_relation_size(indexrelid)) as index_size
FROM pg_stat_user_indexes
ORDER BY idx_scan ASC;

-- Unused indexes
SELECT 
  schemaname,
  tablename,
  indexname,
  pg_size_pretty(pg_relation_size(indexrelid)) as index_size
FROM pg_stat_user_indexes
WHERE idx_scan = 0
ORDER BY pg_relation_size(indexrelid) DESC;

-- Slow queries (pg_stat_statements)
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

-- Table statistics
SELECT 
  schemaname,
  relname as tablename,
  seq_scan,
  seq_tup_read,
  idx_scan,
  idx_tup_fetch,
  n_tup_ins,
  n_tup_upd,
  n_tup_del,
  n_live_tup,
  n_dead_tup,
  last_vacuum,
  last_autovacuum,
  last_analyze,
  last_autoanalyze
FROM pg_stat_user_tables
ORDER BY n_live_tup DESC;
```

### Phase 3: Security Audit
```sql
-- User privileges
SELECT 
  grantee,
  table_schema,
  table_name,
  privilege_type
FROM information_schema.table_privileges
WHERE grantee NOT IN ('postgres', 'rdsadmin')
ORDER BY grantee, table_schema, table_name;

-- Role memberships
SELECT 
  r.rolname as role,
  m.rolname as member,
  r.rolsuper,
  r.rolcreaterole,
  r.rolcreatedb
FROM pg_roles r
JOIN pg_auth_members m ON r.oid = m.roleid
JOIN pg_roles mem ON m.member = mem.oid
WHERE mem.rolname NOT IN ('postgres', 'rdsadmin');

-- Row Level Security
SELECT 
  schemaname,
  tablename,
  rowsecurity
FROM pg_tables
WHERE rowsecurity = true;

-- Policies
SELECT 
  schemaname,
  tablename,
  policyname,
  permissive,
  roles,
  cmd,
  qual,
  with_check
FROM pg_policies;
```

### Phase 4: Data Quality
```sql
-- Null analysis
SELECT 
  table_name,
  column_name,
  COUNT(*) as total_rows,
  COUNT(column_name) as non_null_count,
  COUNT(*) - COUNT(column_name) as null_count,
  ROUND(100.0 * (COUNT(*) - COUNT(column_name)) / COUNT(*), 2) as null_pct
FROM information_schema.columns c
JOIN (
  SELECT table_name, column_name, COUNT(*) as cnt
  FROM information_schema.columns
  GROUP BY table_name, column_name
) c2 USING (table_name, column_name)
GROUP BY table_name, column_name
HAVING COUNT(*) - COUNT(column_name) > 0
ORDER BY null_pct DESC;

-- Duplicate rows (example for specific table)
SELECT 
  column1, column2, COUNT(*) as cnt
FROM your_table
GROUP BY column1, column2
HAVING COUNT(*) > 1;

-- Orphaned records (foreign key violations)
SELECT 
  c.table_name,
  c.column_name,
  COUNT(*) as orphan_count
FROM information_schema.columns c
LEFT JOIN information_schema.key_column_usage kcu
  ON c.table_schema = kcu.table_schema
  AND c.table_name = kcu.table_name
  AND c.column_name = kcu.column_name
WHERE c.table_schema = 'public'
  AND c.data_type IN ('integer', 'bigint', 'uuid')
  AND kcu.column_name IS NULL;
```

### Phase 5: Reporting
Generate:
1. `database-schema-report.md` - Complete schema docs
2. `database-performance-report.md` - Performance findings
3. `database-security-report.md` - Security findings
4. `database-quality-report.md` - Data quality metrics
4. `database-audit-report.md` - Executive summary

## VALIDATION

- [ ] Schema documented
- [ ] Performance bottlenecks identified
- [ ] Security gaps identified
- [ ] Data quality issues found
- [ ] Reports generated

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Connection refused | Check credentials, network |
| Permission denied | Grant required permissions |
| Query timeout | Increase timeout, add indexes |

## COMPLETION CHECKLIST

- [ ] Schema documented
- [ ] Performance analyzed
- [ ] Security audited
- [ ] Data quality checked
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*