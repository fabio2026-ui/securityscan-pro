---
name: securityscan-design-system
description: Professional design system for SecurityScan Pro - SaaS code security scanning platform. Creates modern, trustworthy UI with security-focused aesthetics.
origin: TypeUI-adapted
---

# SecurityScan Pro Design System

## Mission
Create a professional, trustworthy UI for a code security scanning SaaS that conveys reliability, technical expertise, and modern aesthetics.

## Brand
- **Product**: SecurityScan Pro
- **Audience**: Developers, security engineers, DevOps teams
- **Product surface**: Web dashboard, scan reports, payment flows

## Style Foundations

### Visual Style
- Clean, modern, professional
- Security-focused (greens for success, reds for vulnerabilities)
- High contrast for readability
- Minimal decoration, maximum clarity

### Color Palette
```
Primary:    #0EA5E9 (Sky blue - trust, technology)
Secondary:  #1E293B (Slate - professionalism)
Success:    #10B981 (Emerald - secure/clean)
Warning:    #F59E0B (Amber - caution)
Danger:     #EF4444 (Red - vulnerabilities found)
Background: #F8FAFC (Slate-50)
Surface:    #FFFFFF (White)
Text:       #0F172A (Slate-900)
Muted:      #64748B (Slate-500)
```

### Typography Scale
```
Hero:       48px/1.1   font-bold
H1:         36px/1.2   font-bold
H2:         24px/1.3   font-semibold
H3:         20px/1.4   font-semibold
Body:       16px/1.6   font-normal
Small:      14px/1.5   font-normal
Caption:    12px/1.4   font-normal
```

### Spacing Scale
```
xs:  4px
sm:  8px
md:  16px
lg:  24px
xl:  32px
2xl: 48px
3xl: 64px
```

### Radius & Shadows
```
Radius-sm:   4px   (buttons, inputs)
Radius-md:   8px   (cards)
Radius-lg:   12px  (modals)
Radius-full: 9999px (pills, avatars)

Shadow-sm:   0 1px 2px rgba(0,0,0,0.05)
Shadow-md:   0 4px 6px rgba(0,0,0,0.1)
Shadow-lg:   0 10px 15px rgba(0,0,0,0.1)
```

## Accessibility
- Target: WCAG 2.2 AA
- All interactive elements keyboard accessible
- Focus-visible with 2px ring in primary color
- Contrast ratio ≥ 4.5:1 for text
- Screen reader friendly labels

## Component Patterns

### Cards
```html
<div class="bg-white rounded-lg shadow-md p-6 border border-slate-200">
  <!-- Card content -->
</div>
```

### Buttons
```html
<!-- Primary -->
<button class="bg-sky-500 hover:bg-sky-600 text-white px-4 py-2 rounded-md font-medium transition-colors">
  Start Scan
</button>

<!-- Secondary -->
<button class="bg-slate-100 hover:bg-slate-200 text-slate-700 px-4 py-2 rounded-md font-medium transition-colors">
  View Details
</button>

<!-- Danger -->
<button class="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-md font-medium transition-colors">
  Delete
</button>
```

### Form Inputs
```html
<input 
  type="text" 
  class="w-full px-4 py-2 border border-slate-300 rounded-md focus:ring-2 focus:ring-sky-500 focus:border-sky-500 outline-none transition-all"
  placeholder="Repository URL..."
/>
```

### Status Badges
```html
<span class="px-2 py-1 text-sm rounded-full font-medium"
  :class="{
    'bg-emerald-100 text-emerald-700': status === 'secure',
    'bg-red-100 text-red-700': status === 'vulnerable',
    'bg-amber-100 text-amber-700': status === 'scanning',
    'bg-slate-100 text-slate-700': status === 'pending'
  }"
>
  {{ status }}
</span>
```

## Rules: Do
- Use semantic HTML elements
- Include loading states for all async operations
- Show empty states with helpful CTAs
- Use icons from Lucide or Heroicons
- Implement dark mode support
- Ensure responsive design (mobile-first)

## Rules: Don't
- Don't use more than 3 colors per component
- Don't use pure black (#000000)
- Don't use all-caps text
- Don't disable zoom on mobile
- Don't use placeholder-only labels

## Dashboard Layout

### Header
```
┌─────────────────────────────────────────────────────────┐
│  Logo    Dashboard | Scans | Reports | Settings    User │
└─────────────────────────────────────────────────────────┘
```

### Main Content Area
```
┌─────────────────────────────────────────────────────────┐
│  ┌─────────────────┐  ┌─────────────────────────────────┐│
│  │  Scan Stats     │  │  Recent Scans                   ││
│  │  [Cards]        │  │  [Table/List]                   ││
│  └─────────────────┘  └─────────────────────────────────┘│
│  ┌─────────────────────────────────────────────────────┐│
│  │  Vulnerability Overview                              ││
│  │  [Charts/Graphs]                                     ││
│  └─────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────┘
```

## QA Checklist
- [ ] All colors meet WCAG AA contrast
- [ ] Keyboard navigation works
- [ ] Mobile responsive (320px+)
- [ ] Loading states implemented
- [ ] Error states designed
- [ ] Dark mode support (optional)
