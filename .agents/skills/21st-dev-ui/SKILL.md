---
name: 21st-dev-ui
description: "21st.dev UI Components: Premium modern web UI design patterns, glassmorphic cards, luminous gradients, interactive seat pickers, and sleek micro-interactions."
---

# 21st.dev — Better UI Components Design Guide

Best practices inspired by 21st.dev for crafting state-of-the-art web interfaces:

## 1. Visual Hierarchy & Surface Styling
- **Luminous Borders**: `border: 1px solid rgba(255, 255, 255, 0.08)` on dark, with subtle hover glow `box-shadow: 0 0 25px -5px rgba(14, 165, 233, 0.2)`.
- **Glassmorphic Panels**: `backdrop-filter: blur(16px); background: rgba(15, 23, 42, 0.75)`.
- **Subtle Radial Glows**: Soft ambient gradients in background headers (`radial-gradient(ellipse at 50% 0%, rgba(14, 165, 233, 0.12), transparent 70%)`).

## 2. Interactive Components
- **Pill Tab Switches**: Animated active pill indicators with smooth transitions.
- **Flight & Seat Picker Maps**: Real-time visual aircraft cabin layouts (A321/737) with instant seat status indicators (Available, Selected, Reserved) and 1-click deep-link redirects.
- **Micro-Badges**: Clean, colorful carrier tags with logos, departure badges, and price breakdown popovers.
- **Zero Raw IDs**: Never present raw machine UUIDs (e.g. `Q_...`) directly to users; always format into human-friendly cards with origin, destination, carrier, and pricing.
