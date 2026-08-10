# SEO Audit Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** SEO
**Golden Baseline:** v1.0+

---

## PURPOSE

Comprehensive SEO audit for websites and web applications.

## INPUTS

- Target URLs or sitemap
- Search Console access (optional)
- Analytics access (optional)

## OUTPUTS

- `seo-technical-report.md` - Technical SEO findings
- `seo-content-report.md` - Content audit
- `seo-schema-report.md` - Schema markup audit
- `seo-competitive-report.md` - Competitive analysis
- `seo-audit-report.md` - Executive summary

## PREREQUISITES

- Screaming Frog, Sitebulb, or custom crawler
- Google Search Console access
- Ahrefs/Semrush/SimilarWeb (optional)
- Lighthouse CLI

## STEPS

### Phase 1: Technical SEO

#### Crawlability & Indexability
```bash
# Crawl with Screaming Frog (headless)
screamingfrogseospider --crawl "https://example.com" \
  --headless --output-folder ./crawl-results \
  --export-tabs "Internal:All,Response Codes,Page Titles,Meta Description,H1,H2,Images,Directives,Canonical,Pagination,AMP,hreflang,AMP,Structured Data,JavaScript,CSS,External Links,Internal Links,Hash,Hash Fragments,Form,Custom Search,AMP,AMP Validation,AMP Errors,AMP Warnings,AMP Info,AMP Content,AMP Links,AMP Images,AMP Scripts,AMP Styles,AMP Validation Errors,AMP Validation Warnings,AMP Validation Info,AMP Content Errors,AMP Content Warnings,AMP Content Info,AMP Link Errors,AMP Link Warnings,AMP Link Info,AMP Image Errors,AMP Image Warnings,AMP Image Info,AMP Script Errors,AMP Script Warnings,AMP Script Info,AMP Style Errors,AMP Style Warnings,AMP Style Info" \
  --save-crawl

# Or use custom crawler
python crawl.py --url https://example.com --output crawl.json
```

#### Robots.txt & Sitemap
```bash
# Check robots.txt
curl -s https://example.com/robots.txt

# Check sitemap
curl -s https://example.com/sitemap.xml | xmllint --format -
```

#### Indexability Check
```bash
# Check indexation status
site:example.com

# Check for noindex
grep -r "noindex" /crawl/results/
```

### Phase 2: On-Page SEO

#### Meta Tags Audit
```bash
# Extract meta tags from crawl
python audit_meta.py --input crawl.json --output meta-audit.csv
```

```python
# audit_meta.py
import pandas as pd

def audit_meta_tags(df):
    issues = []
    for _, row in df.iterrows():
        url = row['URL']
        title = row['Title 1']
        meta_desc = row['Meta Description 1']
        h1 = row['H1-1']
        
        if pd.isna(title) or len(title) == 0:
            issues.append({'URL': url, 'Issue': 'Missing Title', 'Severity': 'High'})
        elif len(title) > 60:
            issues.append({'URL': url, 'Issue': 'Title too long (>60 chars)', 'Severity': 'Medium'})
        elif len(title) < 30:
            issues.append({'URL': url, 'Issue': 'Title too short (<30 chars)', 'Severity': 'Low'})
        
        if pd.isna(meta_desc) or len(meta_desc) == 0:
            issues.append({'URL': url, 'Issue': 'Missing Meta Description', 'Severity': 'High'})
        elif len(meta_desc) > 160:
            issues.append({'URL': url, 'Issue': 'Meta Description too long (>160 chars)', 'Severity': 'Medium'})
        elif len(meta_desc) < 120:
            issues.append({'URL': url, 'Issue': 'Meta Description too short (<120 chars)', 'Severity': 'Low'})
        
        if pd.isna(h1) or len(h1) == 0:
            issues.append({'URL': url, 'Issue': 'Missing H1', 'Severity': 'High'})
        elif df[df['URL'] == url]['H1-1'].count() > 1:
            issues.append({'URL': url, 'Issue': 'Multiple H1s', 'Severity': 'High'})
    
    return pd.DataFrame(issues)
```

#### Heading Structure
```python
def audit_headings(df):
    for _, row in df.iterrows():
        headings = [row.get(f'H{i}-1') for i in range(1, 7) if pd.notna(row.get(f'H{i}-1'))]
        # Check hierarchy
        levels = [int(h.split('.')[0]) if '.' in h else 1 for h in headings]
        # Check for skipped levels
```

### Phase 3: Technical SEO

#### Core Web Vitals
```bash
# Lighthouse CI
npx lighthouse-ci --config=lighthouse-config.js --url=https://example.com

# Lighthouse config
# lighthouse-config.js
module.exports = {
  ci: {
    collect: {
      numberOfRuns: 3,
      startServerCommand: 'npm run start',
      url: ['https://example.com', 'https://example.com/products', 'https://example.com/blog'],
    },
    assert: {
      assertions: {
        'categories:performance': ['error', {minScore: 0.9}],
        'categories:accessibility': ['error', {minScore: 0.9}],
        'categories:best-practices': ['error', {minScore: 0.9}],
        'categories:seo': ['error', {minScore: 0.9}],
      },
    },
  },
}
```

#### Page Speed
```bash
# PageSpeed Insights API
curl "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=https://example.com&key=YOUR_API_KEY&strategy=mobile&category=PERFORMANCE&category=ACCESSIBILITY&category=BEST_PRACTICES&category=SEO"
```

#### Mobile Usability
```bash
# Mobile-friendly test
curl "https://searchconsole.googleapis.com/v1/urlTestingTools/mobileFriendlyTest:run?url=https://example.com&key=YOUR_API_KEY"
```

### Phase 3: Content SEO

#### Keyword Analysis
```python
# keyword_analysis.py
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

def analyze_keywords(content_df):
    vectorizer = TfidfVectorizer(max_features=100, ngram_range=(1, 3))
    tfidf = vectorizer.fit_transform(content_df['content'])
    
    feature_names = vectorizer.get_feature_names_out()
    scores = tfidf.sum(axis=0).A1
    
    keywords = pd.DataFrame({
        'keyword': feature_names,
        'tfidf_score': scores
    }).sort_values('tfidf_score', ascending=False)
    
    return keywords
```

#### Content Gaps
```bash
# Compare with competitors
python content_gap.py --site example.com --competitors competitor1.com,competitor2.com
```

### Phase 4: Schema Markup Audit

#### Structured Data Validation
```bash
# Schema.org validator
curl -X POST "https://validator.schema.org/validate" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/page"}'

# Rich Results Test
curl "https://searchconsole.googleapis.com/v1/urlTestingTools/richResults:test?url=https://example.com/page&key=YOUR_API_KEY"
```

#### Schema Types Checklist
- [ ] Organization
- [ ] WebSite
- [ ] WebPage / Article / BlogPosting
- [ ] Product / Offer / AggregateRating
- [ ] FAQPage
- [ ] BreadcrumbList
- [ ] LocalBusiness (if applicable)
- [ ] VideoObject / ImageObject
- [ ] FAQPage
- [ ] HowTo / Recipe / Event (if applicable)

### Phase 5: International SEO

#### Hreflang Audit
```bash
# Check hreflang tags
python hreflang_audit.py --input crawl.json --output hreflang-audit.csv
```

```python
# hreflang_audit.py
def audit_hreflang(df):
    issues = []
    for _, row in df.iterrows():
        hreflang_tags = row.get('hreflang', [])
        if not hreflang_tags:
            issues.append({'URL': row['URL'], 'Issue': 'Missing hreflang', 'Severity': 'High'})
        else:
            # Validate codes
            for tag in hreflang_tags:
                if not validate_hreflang(tag):
                    issues.append({'URL': row['URL'], 'Issue': f'Invalid hreflang: {tag}', 'Severity': 'Medium'})
    return issues
```

### Phase 6: Local SEO (if applicable)

#### Google Business Profile
```bash
# Check GBP completeness
# Manual review or API
```

#### Local Citations
```bash
# Citation audit
python citation_audit.py --business "Business Name" --location "City, State"
```

### Phase 7: Reporting
Generate:
1. `seo-technical-report.md` - Technical findings
2. `seo-content-report.md` - Content audit
3. `seo-schema-report.md` - Schema audit
4. `seo-competitive-report.md` - Competitive analysis
5. `seo-audit-report.md` - Executive summary

## VALIDATION

- [ ] Crawl complete
- [ ] Technical issues identified
- [ ] Content gaps identified
- [ ] Schema validated
- [ ] Reports generated

## FAILURE HANDLING

| Error | Recovery |
|-------|----------|
| Crawl timeout | Increase timeout, reduce crawl depth |
| Rate limited | Add delays, rotate IPs |
| JS rendering failed | Use headless browser |

## COMPLETION CHECKLIST

- [ ] Technical audit complete
- [ ] Content audit complete
- [ ] Schema audit complete
- [ ] Reports generated

---

*Workflow v1.0 | Baseline: v1.0+*