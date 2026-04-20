---
name: fixing-accessibility
description: Audit and fix accessibility issues in web interfaces. Ensures WCAG 2.2 AA compliance for keyboard navigation, screen readers, and visual accessibility.
origin: ui-skills
---

# Fixing Accessibility Skill

## When to Use

- Building new UI components
- Reviewing existing interfaces
- Before production deployment
- When receiving accessibility complaints

## Quick Audit Checklist

### Visual
- [ ] Color contrast ≥ 4.5:1 for text
- [ ] Color contrast ≥ 3:1 for UI components
- [ ] Not relying on color alone for information
- [ ] Text can be resized to 200%

### Keyboard
- [ ] All interactive elements keyboard accessible
- [ ] Tab order follows visual order
- [ ] Focus indicators visible
- [ ] No keyboard traps

### Screen Readers
- [ ] Images have alt text
- [ ] Form labels associated
- [ ] Headings in logical order
- [ ] ARIA landmarks present
- [ ] Status messages announced

## Common Fixes

### Missing Alt Text
```html
<!-- BAD -->
<img src="chart.png">

<!-- GOOD -->
<img src="chart.png" alt="Vulnerability scan results showing 3 critical issues">
```

### Poor Contrast
```css
/* BAD - Contrast ratio 2.1:1 */
.text-muted { color: #999; }

/* GOOD - Contrast ratio 7.2:1 */
.text-muted { color: #64748B; }
```

### Missing Focus Styles
```css
/* BAD */
button:focus { outline: none; }

/* GOOD */
button:focus-visible {
  outline: 2px solid #0EA5E9;
  outline-offset: 2px;
}
```

### Unassociated Labels
```html
<!-- BAD -->
<label>Email</label>
<input type="email">

<!-- GOOD -->
<label for="email">Email</label>
<input type="email" id="email">

<!-- OR -->
<label>
  Email
  <input type="email">
</label>
```

### Missing ARIA on Dynamic Content
```html
<!-- BAD -->
<div class="alert">Scan complete!</div>

<!-- GOOD -->
<div class="alert" role="alert" aria-live="polite">
  Scan complete!
</div>
```

## Tools for Testing

- **axe DevTools** - Browser extension
- **Lighthouse** - Chrome DevTools
- **WAVE** - Web accessibility evaluator
- **NVDA/VoiceOver** - Screen readers

## Resources

- [WCAG 2.2 Guidelines](https://www.w3.org/WAI/WCAG22/quickref/)
- [A11y Project Checklist](https://www.a11yproject.com/checklist/)
