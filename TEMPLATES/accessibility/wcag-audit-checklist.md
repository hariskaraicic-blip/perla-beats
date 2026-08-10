# Accessibility Template: WCAG 2.1 AA Compliance Checklist

**Version:** 1.0
**Project:** {{PROJECT_NAME}}
**Date:** {{DATE}}
**Auditor:** {{AUDITOR}}

---

## PERCEIVABLE

### 1.1 Non-text Content (A)
- [ ] All images have alt text
- [ ] Decorative images have alt=""
- [ ] Complex images have long descriptions
- [ ] Audio has transcripts
- [ ] Video has captions

### 1.2 Time-based Media (A/AA)
- [ ] Prerecorded audio has transcript
- [ ] Prerecorded video has captions
- [ ] Live audio has real-time captions
- [ ] Prerecorded video has audio description (AA)

### 1.3 Adaptable (A/AA)
- [ ] Content structure programmatically determinable
- [ ] Reading sequence meaningful
- [ ] Instructions not sensory-only
- [ ] Orientation not restricted

### 1.4 Distinguishable (AA/AAA)
- [ ] Color not only means of conveying info
- [ ] Audio control (pause/stop/volume)
- [ ] Contrast ratio ≥ 4.5:1 (AA) / 7:1 (AAA)
- [ ] Text resize up to 200% without loss
- [ ] No images of text (except logos)
- [ ] Reflow at 320px width
- [ ] Text spacing customizable
- [ ] Content on hover/focus dismissible
- [ ] Focus visible

---

## OPERABLE

### 2.1 Keyboard Accessible (A)
- [ ] All functionality keyboard accessible
- [ ] No keyboard traps
- [ ] Focus order logical
- [ ] Focus visible

### 2.2 Enough Time (A/AAA)
- [ ] Timing adjustable
- [ ] Pause/stop/hide moving content
- [ ] Timeouts extendable

### 2.3 Seizures (A)
- [ ] No content flashes >3 times/second

### 2.4 Navigable (A/AA)
- [ ] Skip links provided
- [ ] Page titles descriptive
- [ ] Focus order logical
- [ ] Link purpose clear from context
- [ ] Multiple navigation methods
- [ ] Headings and labels descriptive

### 2.5 Input Modalities (AAA)
- [ ] Pointer gestures have alternatives
- [ ] Pointer cancellation available
- [ ] Label in name
- [ ] Motion actuation alternatives
- [ ] Target size ≥ 44x44 CSS pixels

---

## UNDERSTANDABLE

### 3.1 Readable (A/AAA)
- [ ] Page language specified
- [ ] Parts language specified
- [ ] Unusual words defined
- [ ] Abbreviations expanded

### 3.2 Predictable (A/AA)
- [ ] Consistent navigation
- [ ] Consistent identification
- [ ] Consistent functionality
- [ ] Change on request only

### 3.3 Input Assistance (A/AA/AAA)
- [ ] Error identification
- [ ] Labels/instructions provided
- [ ] Error suggestions
- [ ] Error prevention (legal/financial/data)

---

## ROBUST

### 4.1 Compatible (A)
- [ ] Valid HTML
- [ ] ARIA used correctly
- [ ] Name, role, value exposed
- [ ] Status messages announced

---

## TESTING RESULTS

| Criterion | Status | Notes |
|-----------|--------|-------|
| 1.1 Non-text Content | {{STATUS_1_1}} | {{NOTES_1_1}} |
| 1.2 Time-based Media | {{STATUS_1_2}} | {{NOTES_1_2}} |
| 1.3 Adaptable | {{STATUS_1_3}} | {{NOTES_1_3}} |
| 1.4 Distinguishable | {{STATUS_1_4}} | {{NOTES_1_4}} |
| 2.1 Keyboard Accessible | {{STATUS_2_1}} | {{NOTES_2_1}} |
| 2.2 Enough Time | {{STATUS_2_2}} | {{NOTES_2_2}} |
| 2.3 Seizures | {{STATUS_2_3}} | {{NOTES_2_3}} |
| 2.4 Navigable | {{STATUS_2_4}} | {{NOTES_2_4}} |
| 3.1 Readable | {{STATUS_3_1}} | {{NOTES_3_1}} |
| 3.2 Predictable | {{STATUS_3_2}} | {{NOTES_3_2}} |
| 3.3 Input Assistance | {{STATUS_3_3}} | {{NOTES_3_3}} |
| 4.1 Compatible | {{STATUS_4_1}} | {{NOTES_4_1}} |

---

## TOOLS USED
- [ ] axe-core
- [ ] Lighthouse
- [ ] WAVE
- [ ] NVDA/JAWS/VoiceOver
- [ ] Keyboard-only testing
- [ ] Zoom 200%/400%
- [ ] High contrast mode

---

## SIGN-OFF

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Accessibility Lead | {{ACCESSIBILITY_LEAD}} | | |
| QA Lead | {{QA_LEAD}} | | |
| Product Owner | {{PO}} | | |

---

**Completed:** {{COMPLETION_DATE}}
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)