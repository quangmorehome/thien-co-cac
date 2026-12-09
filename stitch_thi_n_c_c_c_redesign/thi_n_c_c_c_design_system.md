---
name: "Thiên Cơ Các — Cổ Phong Tình Báo"
description: "A refined dark-mode editorial intelligence design system blending classical East Asian pavilion aesthetics with high-legibility modern typography."
---

## Overview

Thiên Cơ Các is a personal public-intelligence and news-gathering pavilion designed for focused, distraction-free reading on both mobile PWAs and desktop screens. The design system blends the atmospheric "Cổ Phong" (classical East Asian) identity with a subtle Imperial Jade Green ombre background—fading from deep jade (`#0B2E22`) into neutral obsidian-charcoal (`#09100D`) so surfaces stay balanced without heavy color cast—paired with metallic gold accents and crisp ivory-neutral typography.

## Colors

The palette is strictly dark-first, using an **ombre** backdrop (`from-ombre-jade via-surface to-surface-container-lowest`) that softens the imperial jade tint into neutral dark charcoal. Tonal surface containers step outward subtly from `#161D1A` to `#242C28`.

- **Primary (Metallic Gold):** `#F2CA50` for active navigation, masthead, source labels, and primary calls to action; `#D4AF37` for metallic gold containers.
- **Ombre Backdrop (Imperial Jade):** `#0B2E22` fading into `#0E1512` and `#09100D` for atmospheric depth without overwhelming the reading surface.
- **Secondary (Cinnabar Seal):** `#871F1D` and `#FFB4AC` for rumors, urgent alerts, and classical seal badges.
- **Neutral Ink:** Clean ivory `#DDE4DF` for primary headlines and body text; soft sage-silver `#B6CBC0` for metadata and timestamps.

```yaml
colors:
  ombre-jade: "#0B2E22"
  ombre-smoky-violet: "#251E35"
  smoky-surface: "#15121C"
  smoky-container: "#1E1928"
  smoky-border: "#3D3452"
  ombre-crimson: "#2E0B0E"
  crimson-surface: "#12090B"
  crimson-container: "#1C1013"
  crimson-border: "#4F2328"
  crimson-accent: "#E56B6F"
  ombre-ocean: "#082A3E"
  ocean-surface: "#0B1722"
  ocean-container: "#112233"
  ocean-container-high: "#172E44"
  ocean-border: "#254663"
  ocean-orange: "#F59E42"
  silver-ink: "#D6DCE2"
  silver-muted: "#9FB3C8"
  primary: "#F2CA50"
  on-primary: "#3C2F00"
  primary-container: "#D4AF37"
  on-primary-container: "#554300"
  secondary: "#FFB4AC"
  on-secondary: "#670509"
  secondary-container: "#871F1D"
  on-secondary-container: "#FF9990"
  tertiary: "#BFCDFF"
  on-tertiary: "#082B72"
  success: "#86D680"
  on-success: "#0D290C"
  success-container: "#183617"
  on-success-container: "#A7F3A0"
  error: "#FFB4AB"
  on-error: "#690005"
  error-container: "#93000A"
  on-error-container: "#FFDAD6"
  background: "#0E1512"
  on-background: "#DDE4DF"
  surface: "#0E1512"
  surface-dim: "#0E1512"
  surface-bright: "#333B37"
  surface-container-lowest: "#09100D"
  surface-container-low: "#161D1A"
  surface-container: "#1A211E"
  surface-container-high: "#242C28"
  surface-container-highest: "#2F3633"
  on-surface: "#DDE4DF"
  surface-variant: "#384B42"
  on-surface-variant: "#B6CBC0"
  outline: "#81958B"
  outline-variant: "#384B42"
  inverse-surface: "#DDE4DF"
  inverse-on-surface: "#2B322F"
  inverse-primary: "#735C00"
```

## Typography

A dual-font editorial pairing balances classical gravitas with effortless scanning across Vietnamese diacritics:

- **Noto Serif** (`headline`): Reserved for the masthead ("Thiên Cơ Các"), section titles, and news article headlines where editorial authority matters.
- **Commissioner** (`body`): A clean humanist sans-serif used for article summaries, navigation labels, filter tabs, and status tags, ensuring crisp legibility at 13px–16px.
- **Spline Sans Mono** (`mono`): Used for timestamps, source counts, and tabular metrics with `tabular-nums`.

```yaml
typography:
  display-lg:
    fontFamily: "Noto Serif"
    fontSize: 36px
    fontWeight: 600
    lineHeight: 44px
    letterSpacing: -0.25px
  display-lg-mobile:
    fontFamily: "Noto Serif"
    fontSize: 28px
    fontWeight: 600
    lineHeight: 36px
    letterSpacing: 0px
  headline-lg:
    fontFamily: "Noto Serif"
    fontSize: 26px
    fontWeight: 600
    lineHeight: 34px
    letterSpacing: 0px
  headline-md:
    fontFamily: "Noto Serif"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: 0px
  title-lg:
    fontFamily: "Noto Serif"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 26px
    letterSpacing: 0px
  title-md:
    fontFamily: "Commissioner"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0.1px
  body-lg:
    fontFamily: "Commissioner"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.25px
  label-md:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.25px
  label-sm:
    fontFamily: "Commissioner"
    fontSize: 11px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.4px
  mono-sm:
    fontFamily: "Spline Sans Mono"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

The layout adapts seamlessly between a focused mobile PWA and a structured desktop workspace:

- **Mobile (`< 768px`):** Single-column fluid layout with `16px` horizontal page padding, a compact masthead header, segmented sub-navigation, and a fixed bottom navigation bar for the three zones (`Ngoại Các`, `Nội Các`, `Cấm Địa`).
- **Desktop (`>= 1024px`):** Persistent `240px` left navigation rail housing the masthead and the three zones, paired with a max-width `1120px` main content canvas using a 12-column grid (e.g., 8-column primary news feed alongside a 4-column Mật Báo status & quick-filter sidebar).

A strict `4px` base unit (`8px` primary step) governs all spacing:

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 40px
  page-margin: 24px
```

## Elevation & Depth

Hierarchy is communicated through **tonal surface stepping** and subtle `1px` ghost borders (`outline-variant` at low visual weight) rather than heavy drop shadows or double-inset frames. Interactive news cards sit on `surface-container-low` (`#1E1B17`) and step up to `surface-container` (`#221F1B`) on hover, while featured "Mật Báo" summaries sit on `surface-container` with a crisp `1px` `outline-variant` border.

## Shapes

Shapes balance classical manuscript precision with modern touch comfort—avoiding both harsh `0px` raw corners and overly bubbly pills on cards:

- Cards and containers use `8px` (`DEFAULT`) or `12px` (`md`).
- Segmented tabs and buttons use `6px` (`sm`) or `8px` (`DEFAULT`).
- Status and certainty badges use `9999px` (`full`) pills so they read clearly as compact metadata seals.

```yaml
rounded:
  sm: 6px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  full: 9999px
```

## Motion & Micro-interaction

Motion is restrained, deliberate, and calm—evoking the turning of a page or the placement of a seal. Interactive state transitions (tab switches, card hover, filter chips) resolve within `150ms` using `ease-out`, while view transitions enter smoothly at `240ms`. Respect `prefers-reduced-motion`.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 240ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone:** Concise, authoritative, and calm—like a seasoned intelligence archivist. Avoid filler or hype.
- **Terminology:** Preserve the classical Vietnamese naming: `Ngoại Các` (外), `Nội Các` (內), `Cấm Địa` (禁), `Đại Sảnh`, `Thiên Cơ Bảng`, `Thiên Hạ`, `Pháp Lệnh`, `Phong Văn`, `Mật Báo`.
- **Metadata Economy:** Each news card displays at most 3 scannable metadata signals (Source + Relative Time, Certainty Seal, Impact/AI badge) so the headline and summary remain the focal point.
- **Numbers & Time:** Use Vietnamese relative timestamps (`12 phút trước`, `2 giờ trước`) and `24h` time (`14:30 · 08/12`) with `tabular-nums`.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Tabs** → `@components/tabs.html` — `tabs-horizontal`, `tabs-with-icon`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`
