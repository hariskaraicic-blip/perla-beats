# Accessibility Checklist Template

**Version:** 1.0
**Audit ID:** {{AUDIT_ID}}
**Date:** {{DATE}}
**Auditor:** {{AUDITOR}}
**Scope:** {{SCOPE}}
**WCAG Version:** 2.1 Level AA

---

## PERCEIVABLE

### 1.1 Non-text Content
- [ ] All images have alt text
- [ ] Decorative images have alt=""
- [ ] Complex images have long descriptions
- [ ] Audio has transcripts
- [ ] Video has captions
- [ ] Live audio has real-time captions

### 1.2 Time-based Media
- [ ] Prerecorded audio has transcript
- [ ] Prerecorded video has captions
- [ ] Live audio has real-time captions
- [ ] Prerecorded video has audio description
- [ ] Sign language for prerecorded video (AAA)

### 1.3 Adaptable
- [ ] Content structure programmatically determinable
- [ ] Reading sequence meaningful
- [ ] Instructions not sensory-only
- [ ] Orientation not restricted
- [ ] Input purpose identifiable

### 1.4 Distinguishable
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

### 2.1 Keyboard Accessible
- [ ] All functionality keyboard accessible
- [ ] No keyboard traps
- [ ] Keyboard shortcuts disableable/remappable
- [ ] Focus order logical
- [ ] Focus visible

### 2.2 Enough Time
- [ ] Timing adjustable
- [ ] Pause/stop/hide moving content
- [ ] Timeouts extendable
- [ ] Interruptions suppressible
- [ ] Re-authentication preserves data

### 2.3 Seizures and Physical Reactions
- [ ] No content flashes >3 times/second
- [ ] Motion animation disableable

### 2.4 Navigable
- [ ] Skip links provided
- [ ] Page titles descriptive
- [ ] Focus order logical
- [ ] Link purpose clear from context
- [ ] Multiple navigation methods
- [ ] Headings and labels descriptive
- [ ] Focus visible

### 2.5 Input Modalities
- [ ] Pointer gestures have alternatives
- [ ] Pointer cancellation available
- [ ] Label in name
- [ ] Motion actuation alternatives
- [ ] Target size ≥ 44x44 CSS pixels
- [ ] Concurrent input mechanisms

---

## UNDERSTANDABLE

### 3.1 Readable
- [ ] Page language specified
- [ ] Parts language specified
- [ ] Unusual words defined
- [ ] Abbreviations expanded
- [ ] Reading level appropriate
- [ ] Pronunciation available

### 3.2 Predictable
- [ ] Consistent navigation
- [ ] Consistent identification
- [ ] Consistent functionality
- [ ] Change on request only
- [ ] Consistent help

### 3.3 Input Assistance
- [ ] Error identification
- [ ] Labels/instructions provided
- [ ] Error suggestions
- [ ] Error prevention (legal/financial/data)
- [ ] Context-sensitive help

---

## ROBUST

### 4.1 Compatible
- [ ] Valid HTML
- [ ] ARIA used correctly
- [ ] Name, role, value exposed
- [ ] Status messages announced
- [ ] Custom components accessible

---

## TESTING CHECKLIST

### Automated Testing
- [ ] axe-core / axe-cli
- [ ] Lighthouse accessibility
- [ ] WAVE evaluation
- [ ] axe-core CI integration

### Manual Testing
- [ ] Keyboard navigation
- [ ] Screen reader (NVDA/JAWS/VoiceOver)
- [ ] Zoom 200% / 400%
- [ ] High contrast mode
- [ ] Keyboard-only navigation
- [ ] Screen reader (NVDA/JAWS/VoiceOver)
- [ ] Mobile screen reader (TalkBack/VoiceOver)

### Assistive Technology
- [ ] NVDA (Windows)
- [ ] JAWS (Windows)
- [ ] VoiceOver (macOS/iOS)
- [ ] TalkBack (Android)
- [ ] Dragon NaturallySpeaking
- [ ] Switch control
- [ ] Braille display

---

## DOCUMENTATION

- [ ] Accessibility statement published
- [ ] Conformance claim (WCAG 2.1 AA)
- [ ] Known issues documented
- [ ] Feedback mechanism
- [ ] Regular review schedule

---

## SIGN-OFF

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Accessibility Lead | {{ACCESSIBILITY_LEAD}} | | |
| QA Lead | {{QA_LEAD}} | | |
| Product Owner | {{PO}} | | |

---

**Audit Completed:** {{COMPLETION_TIMESTAMP}}
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)