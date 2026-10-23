---
name: lighthouse-audit
description: "🔹 Lighthouse: Performance, accessibility (a11y), SEO, and best-practices auditing framework for web applications."
---

# 🔹 Lighthouse — Performance & SEO Auditing

Guidelines for maintaining 95+ Lighthouse scores across web deliverables:

## 1. Performance
- Minimize main-thread work; use CSS transitions and hardware-accelerated transforms.
- Ensure high-DPI canvas charts explicitly declare width/height and avoid layout thrashing.
- Optimize asset delivery and avoid render-blocking external scripts.

## 2. Accessibility (a11y)
- Maintain minimum 4.5:1 color contrast ratio for all text elements.
- Ensure all interactive buttons, tabs, and form controls have accessible labels and minimum 44x44px touch targets.
- Provide proper ARIA roles (`role="tab"`, `aria-selected`, `aria-label`).

## 3. SEO & Best Practices
- Strict semantic heading hierarchy (`h1` -> `h2` -> `h3`).
- Valid meta viewport, title tags (<60 chars), meta descriptions (120-155 chars).
- Clean Open Graph and Twitter Card tags.
