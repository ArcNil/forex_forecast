---
name: Apex Finance Dark
colors:
  surface: '#051424'
  surface-dim: '#051424'
  surface-bright: '#2c3a4c'
  surface-container-lowest: '#010f1f'
  surface-container-low: '#0d1c2d'
  surface-container: '#122131'
  surface-container-high: '#1c2b3c'
  surface-container-highest: '#273647'
  on-surface: '#d4e4fa'
  on-surface-variant: '#c6c5d5'
  inverse-surface: '#d4e4fa'
  inverse-on-surface: '#233143'
  outline: '#908f9e'
  outline-variant: '#454653'
  surface-tint: '#bdc2ff'
  primary: '#bdc2ff'
  on-primary: '#131e8c'
  primary-container: '#818cf8'
  on-primary-container: '#101b8a'
  inverse-primary: '#4953bc'
  secondary: '#bcc7de'
  on-secondary: '#263143'
  secondary-container: '#3e495d'
  on-secondary-container: '#aeb9d0'
  tertiary: '#bec6e0'
  on-tertiary: '#283044'
  tertiary-container: '#8d95ad'
  on-tertiary-container: '#262e42'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#e0e0ff'
  primary-fixed-dim: '#bdc2ff'
  on-primary-fixed: '#000767'
  on-primary-fixed-variant: '#2f3aa3'
  secondary-fixed: '#d8e3fb'
  secondary-fixed-dim: '#bcc7de'
  on-secondary-fixed: '#111c2d'
  on-secondary-fixed-variant: '#3c475a'
  tertiary-fixed: '#dae2fd'
  tertiary-fixed-dim: '#bec6e0'
  on-tertiary-fixed: '#131b2e'
  on-tertiary-fixed-variant: '#3f465c'
  background: '#051424'
  on-background: '#d4e4fa'
  surface-variant: '#273647'
typography:
  headline-xl:
    fontFamily: manrope
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: manrope
    fontSize: 32px
    fontWeight: '600'
    lineHeight: 40px
    letterSpacing: -0.01em
  headline-lg-mobile:
    fontFamily: manrope
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  headline-md:
    fontFamily: manrope
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
  body-lg:
    fontFamily: inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: 28px
  body-md:
    fontFamily: inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-sm:
    fontFamily: inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-caps:
    fontFamily: jetbrainsMono
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 16px
    letterSpacing: 0.05em
  data-mono:
    fontFamily: jetbrainsMono
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  unit: 4px
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 40px
  container-max: 1440px
  gutter: 24px
---

## Brand & Style
The design system evolves into a high-end, institutional dark mode tailored for serious financial management and data-heavy environments. The brand personality is authoritative yet modern, evoking a sense of "digital vault" security and precision.

The style is a hybrid of **Minimalism** and **Glassmorphism**. It utilizes deep midnight tones to reduce eye strain during long analytical sessions, while using subtle translucency and light-refracting borders to define hierarchy. The aesthetic avoids pure blacks to maintain a sense of depth and luxury, favoring high-contrast typography and precise, technical details.

## Colors
This design system utilizes a specialized dark palette to ensure accessibility and depth.

- **Primary (#818cf8):** An optimized Indigo-400. This is shifted from the standard brand indigo to a lighter, more vibrant tint to ensure a 4.5:1 contrast ratio against the midnight backgrounds.
- **Surface/Tertiary (#0f172a):** The "Midnight" base. Used for the primary background of the application.
- **Container/Secondary (#1e293b):** The "Slate-800" layer. Used for cards, navigation rails, and elevated surfaces.
- **Neutral (#94a3b8):** Low-emphasis text and iconography.
- **Accent Success/Error:** Use emerald-400 for growth/positive values and rose-400 for negative/alert values to ensure visibility against the dark base.

## Typography
The typography system prioritizes clarity for complex financial data. 

- **Manrope** is used for headlines to provide a modern, structural feel that balances the technical nature of finance with a contemporary aesthetic.
- **Inter** handles all body copy and interface text, ensuring maximum legibility across all resolutions.
- **JetBrains Mono** is utilized for labels and numerical data. The monospaced nature ensures that columns of currency and percentages align perfectly for easier scanning.

Text colors should follow a strict hierarchy:
- **High Emphasis:** #f8fafc (Slate-50)
- **Medium Emphasis:** #cbd5e1 (Slate-300)
- **Disabled/Placeholder:** #475569 (Slate-600)

## Layout & Spacing
The layout follows a **Fluid Grid** model with strict 4px increments. 

- **Desktop:** 12-column grid, 24px gutters, 40px minimum side margins.
- **Tablet:** 8-column grid, 16px gutters, 24px side margins.
- **Mobile:** 4-column grid, 12px gutters, 16px side margins.

Use white space aggressively to separate distinct financial modules (e.g., Portfolio Summary vs. Transaction History). Large "Stage" areas for data visualization should use `xl` padding to emphasize the importance of the charts.

## Elevation & Depth
In this dark mode environment, depth is communicated through **Tonal Layering** and **Subtle Inner Glows** rather than heavy drop shadows.

- **Level 0 (Base):** #0f172a. The main canvas.
- **Level 1 (Cards/Sidebar):** #1e293b. Slightly lighter, used for primary content containers.
- **Level 2 (Modals/Popovers):** #334155. Used for elements that float above the main UI. 

To define edges on dark surfaces, use a **1px solid border** with 10% opacity white (#ffffff1a). For active states or high-priority modals, apply a subtle indigo-tinted outer glow (`0px 4px 20px rgba(129, 140, 248, 0.15)`).

## Shapes
The shape language is "Calculated Softness." Elements use a 0.5rem base radius to feel approachable but retain a professional, geometric structure. 

- **Standard Buttons & Inputs:** 0.5rem (8px)
- **Cards & Sections:** 1rem (16px)
- **Status Tags/Chips:** Full pill (999px)

Interactive elements should never be fully sharp, as the roundedness helps differentiate UI components from the rigid lines of data charts and tables.

## Components
- **Buttons:** 
  - *Primary:* Solid Indigo-400 background with Slate-950 text.
  - *Secondary:* Ghost style with 1px border (#334155) and Slate-50 text.
- **Input Fields:** Background set to #0f172a (base) with a 1px #334155 border. On focus, the border transitions to Indigo-400 with a subtle outer glow.
- **Cards:** Use #1e293b background. To enhance the premium feel, add a subtle top-down linear gradient (from 5% white to transparent).
- **Data Tables:** Use #1e293b for headers with JetBrains Mono labels. Rows should have a subtle #ffffff05 hover state. No vertical borders; use horizontal dividers in #334155 only.
- **Chips:** Small, pill-shaped indicators using low-opacity fills (e.g., Success is Emerald-400 at 10% opacity with Emerald-400 text).
- **Charts:** Use a custom-tuned palette for Dark Mode: Indigo-400, Cyan-400, Violet-400, and Emerald-400. Ensure line weights are at least 2px for visibility.