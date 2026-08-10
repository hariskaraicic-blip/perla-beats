# UX Workflow

**Version:** 1.0.0
**Created:** 2026-08-01
**Category:** UX
**Golden Baseline:** v1.0+

---

## PURPOSE

Comprehensive UX workflow for user research, design, testing, and handoff.

## INPUTS

- Project brief
- User personas
- Business requirements
- Technical constraints

## OUTPUTS

- `ux-research-report.md` - Research findings
- `ux-design-spec.md` - Design specifications
- `ux-test-report.md` - Usability test results
- `ux-handoff-package.zip` - Design handoff assets

## PREREQUISITES

- Figma/FigJam access
- User testing platform (UserTesting, Lookback)
- Analytics access (Hotjar, FullStory, Mixpanel)
- Prototyping tool

## STEPS

### Phase 1: Discovery & Research

#### Stakeholder Interviews
```bash
# Interview script
1. What problem are we solving?
2. Who are the users?
3. What are the success metrics?
4. What are the constraints?
5. What existing research exists?
```

#### User Research
```bash
# Methods
- Qualitative: Interviews (5-8 users), contextual inquiry
- Quantitative: Surveys (50+ responses), analytics audit
- Synthesis: Affinity mapping, persona creation, journey maps
```

#### Competitive Analysis
```bash
# Competitive UX audit
1. Identify 5-10 competitors
2. Heuristic evaluation (Nielsen's 10)
3. Feature comparison matrix
4. UX pattern library
```

### Phase 2: Definition & Strategy

#### Problem Definition
```markdown
# Problem Statement
**User:** [Persona]
**Problem:** [What they struggle with]
**Impact:** [Business/user impact]
**Success:** [How we measure success]
```

#### Information Architecture
```bash
# IA deliverables
- Site map / app map
- Content inventory
- Navigation structure
- Taxonomy / labeling
- User flows (happy path + edge cases)
```

#### Design Strategy
```markdown
# Design Strategy
**Principles:** [3-5 guiding principles]
**Patterns:** [Reusable patterns identified]
**Priorities:** [MVP vs Phase 2]
**Constraints:** [Technical, timeline, budget]
```

### Phase 3: Design & Prototyping

#### Low-Fidelity Wireframes
```bash
# Wireframe checklist
- [ ] Key screens (5-10)
- [ ] Navigation flow
- [ ] Content hierarchy
- [ ] Interaction annotations
- [ ] Responsive breakpoints
```

#### High-Fidelity Design
```bash
# Design system compliance
- [ ] Color tokens
- [ ] Typography scale
- [ ] Spacing system
- [ ] Component library
- [ ] Icon system
- [ ] Dark mode
```

#### Interactive Prototyping
```bash
# Prototype fidelity
- [ ] Clickable prototype (Figma)
- [ ] Key user flows
- [ ] Error states
- [ ] Loading states
- [ ] Micro-interactions
```

### Phase 4: Usability Testing

#### Test Planning
```markdown
# Test Plan
**Objectives:** [What we're testing]
**Participants:** [5-8 users matching personas]
**Tasks:** [5-8 realistic tasks]
**Metrics:** [Success rate, time, errors, SUS]
**Script:** [Moderated/unmoderated script]
```

#### Test Execution
```bash
# Testing methods
- Moderated remote (Zoom + screen share)
- Unmoderated (UserTesting, Maze)
- In-person (lab or field)
- A/B testing (live)
```

#### Analysis & Reporting
```markdown
# Test Report
**Summary:** [Key findings]
**Severity:** [Critical/High/Medium/Low]
**Recommendations:** [Prioritized]
**Quotes:** [User verbatims]
**Video clips:** [Key moments]
```

### Phase 5: Design Handoff

#### Handoff Package
```bash
# Handoff contents
- Figma file (organized, named)
- Component specs (props, states, variants)
- Interaction specs (timing, easing, triggers)
- Responsive specs (breakpoints)
- Accessibility annotations
- Design tokens export (JSON)
- Icon assets (SVG, optimized)
- Image assets (WebP, responsive sizes)
```

#### Developer Collaboration
```bash
# Handoff meeting
1. Walk through key flows
2. Clarify interactions
3. Discuss technical constraints
4. Agree on component APIs
5. Schedule design QA
```

### Phase 6: Design QA & Iteration

#### Design QA Checklist
```markdown
# Design QA
- [ ] Visual fidelity (pixel-perfect)
- [ ] Responsive behavior
- [ ] Interaction accuracy
- [ ] Accessibility (focus, contrast, ARIA)
- [ ] Content accuracy
- [ ] Edge cases (empty, error, loading)
- [ ] Performance (image sizes, animations)
```

#### Iteration Cycle
```bash
# Feedback loop
1. Design QA findings → Jira/GitHub issues
2. Developer fixes → Deploy to staging
3. Design review → Approve/Request changes
4. Repeat until design sign-off
```

## VALIDATION

- [ ] Research completed with 5+ users
- [ ] Design system compliance > 95%
- [ ] Usability test SUS > 68
- [ ] Design QA pass rate > 90%
- [ ] Handoff package complete

## FAILURE HANDLING

| Issue | Recovery |
|-------|----------|
| Low test recruitment | Extend timeline, broaden criteria |
| Design-dev misalignment | Schedule alignment workshop |
| Scope creep | Prioritize with PM, phase 2 backlog |

## COMPLETION CHECKLIST

- [ ] Research report delivered
- [ ] Design specs complete
- [ ] Prototype validated
- [ ] Usability test report delivered
- [ ] Handoff package delivered
- [ ] Design QA complete
- [ ] Sign-off obtained

---

*Workflow v1.0 | Baseline: v1.0+*