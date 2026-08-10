# Knowledge Base: Accessibility Standards

**Version:** 1.0
**Category:** Standards
**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)

---

## ACCESSIBILITY PRINCIPLES

### WCAG 2.1/2.2 Compliance
- **Level A**: Minimum accessibility
- **Level AA**: Standard compliance (target)
- **Level AAA**: Enhanced accessibility

### Four Principles (POUR)
1. **Perceivable** - Information perceivable by all senses
2. **Operable** - Interface operable by all inputs
3. **Understandable** - Content and operation understandable
4. **Robust** - Compatible with current/future tools

---

## PERCEIVABLE

### 1.1 Non-text Content (A)
- All images have `alt` text
- Decorative images: `alt=""` or `role="presentation"`
- Complex images: long descriptions via `aria-describedby`
- Audio: transcripts provided
- Video: captions provided
- Live audio: real-time captions

### 1.2 Time-based Media (A/AA)
- Prerecorded audio: transcript
- Prerecorded video: captions
- Live audio: real-time captions
- Prerecorded video: audio description (AA)
- Sign language (AAA)

### 1.3 Adaptable (A/AA)
- Content structure programmatically determinable
- Correct reading sequence
- Instructions not sensory-only
- Orientation not restricted
- Input purpose identifiable (autocomplete)

### 1.4 Distinguishable (AA/AAA)
- Color not only means of conveying info
- Audio control (pause/stop/volume)
- Contrast ratio ≥ 4.5:1 (AA) / 7:1 (AAA)
- Text resize up to 200% without loss
- No images of text (except logos)
- Reflow at 320px width
- Text spacing customizable
- Content on hover/focus dismissible
- Focus visible

---

## OPERABLE

### 2.1 Keyboard Accessible (A)
- All functionality keyboard accessible
- No keyboard traps
- Keyboard shortcuts disableable/remappable
- Focus order logical
- Focus visible

### 2.2 Enough Time (A/AAA)
- Timing adjustable
- Pause/stop/hide moving content
- Timeouts extendable
- Interruptions suppressible
- Re-authentication preserves data

### 2.3 Seizures (A)
- No content flashes >3 times/second
- Motion animation disableable

### 2.4 Navigable (A/AA)
- Skip links provided
- Page titles descriptive
- Focus order logical
- Link purpose clear from context
- Multiple navigation methods
- Headings and labels descriptive
- Focus visible

### 2.5 Input Modalities (AAA)
- Pointer gestures have alternatives
- Pointer cancellation available
- Label in name
- Motion actuation alternatives
- Target size ≥ 44x44 CSS pixels
- Concurrent input mechanisms

---

## UNDERSTANDABLE

### 3.1 Readable (A/AAA)
- Page language specified
- Parts language specified
- Unusual words defined
- Abbreviations expanded
- Reading level appropriate
- Pronunciation available

### 3.2 Predictable (A/AA)
- Consistent navigation
- Consistent identification
- Consistent functionality
- Change on request only
- Consistent help

### 3.3 Input Assistance (A/AA/AAA)
- Error identification
- Labels/instructions provided
- Error suggestions
- Error prevention (legal/financial/data)
- Context-sensitive help

---

## ROBUST

### 4.1 Compatible (A)
- Valid HTML
- ARIA used correctly
- Name, role, value exposed
- Status messages announced
- Custom components accessible

---

## IMPLEMENTATION CHECKLIST

### Semantic HTML
- [ ] Proper heading hierarchy (h1-h6)
- [ ] Landmarks (header, nav, main, aside, footer)
- [ ] Lists for grouped items
- [ ] Tables with headers
- [ ] Forms with labels
- [ ] Buttons for actions

### Forms
- [ ] Labels associated with inputs
- [ ] Required fields marked
- [ ] Error messages accessible
- [ ] Error suggestions provided
- [ ] Instructions clear
- [ ] Autocomplete attributes

### Images & Media
- [ ] Alt text for all images
- [ ] Decorative images hidden
- [ ] Complex images described
- [ ] Captions on videos
- [ ] Transcripts for audio
- [ ] No auto-play audio

### Color & Contrast
- [ ] 4.5:1 ratio (AA) / 7:1 (AAA)
- [ ] No color-only info
- [ ] Focus indicators visible
- [ ] High contrast mode works
- [ ] Color not sole indicator

### Navigation
- [ ] Skip to main content link
- [ ] Keyboard navigation works
- [ ] Focus order logical
- [ ] Focus visible
- [ ] Skip links provided
- [ ] Breadcrumbs for deep sites

### ARIA
- [ ] Used only when needed
- [ ] Roles correct
- [ ] States/values correct
- [ ] Live regions for updates
- [ ] No redundant ARIA

---

## TESTING REQUIREMENTS

### Automated
- [ ] axe-core integration
- [ ] Lighthouse CI
- [ ] WAVE evaluation
- [ ] CI integration

### Manual Testing
- [ ] Keyboard-only navigation
- [ ] Screen reader (NVDA/JAWS/VoiceOver)
- [ ] Zoom 200%/400%
- [ ] High contrast mode
- [ ] Mobile screen readers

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

## VALIDATION CRITERIA

- [ ] WCAG 2.1 AA compliant
- [ ] Semantic HTML structure
- [ ] All images have alt text
- [ ] Form labels properly associated
- [ ] Focus visible and logical
- [ ] Color contrast AA compliant
- [ ] Keyboard navigable
- [ ] Screen reader tested
- [ ] ARIA used correctly
- [ ] Focus management in modals
- [ ] Error messages accessible
- [ ] Language declared
- [ ] Zoom to 200% works

---

**Last Updated:** 2026-08-01
**Baseline:** SYSTEM_BASELINE_2026-08-01 (Golden v1.0)