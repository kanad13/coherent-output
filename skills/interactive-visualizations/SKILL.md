---
name: interactive-visualizations
description: Builds self-contained, interactive HTML visualizations, simulations, calculators, and visual explainers. Use when the user asks for an interactive visual, chart, dashboard, or animated explanation. Do not use for plain prose or static Markdown diagrams.
---

# Interactive Visualizations

Build one self-contained, interactive `.html` file with all CSS and JavaScript inline. Deliver it through the active host's normal file or artifact mechanism without assuming host-specific paths, embed tags, or shell commands.

## Self-Contained Styling & Theming

- **Zero external dependencies:** Write all styles in inline `<style>` and all logic in inline `<script>`.
- **Dual-layer light and dark themes:** Set `color-scheme: light dark;` on `:root`. Define local fallback tokens on `:root` (`--ui-bg`, `--ui-surface`, `--ui-border`, `--ui-text`, `--ui-muted`, `--ui-accent`, `--ui-accent-fg`, `--ui-success`, `--ui-warning`, `--ui-error`, `--ui-chart-1` through `--ui-chart-6`) with light defaults and a `@media (prefers-color-scheme: dark)` override. Never declare host token names (`--background`, `--card`, `--foreground`, `--border`, `--primary`, `--primary-foreground`) on `:root`.
- **Fallback references:** Reference host tokens with local fallbacks in styles, for example `var(--foreground, var(--ui-text))`, `var(--card, var(--ui-surface))`, `var(--background, var(--ui-bg))`, `var(--border, var(--ui-border))`, `var(--primary, var(--ui-accent))`, and `var(--primary-foreground, var(--ui-accent-fg))`. Never hardcode hex colors outside `:root` or use `var(--vscode-*)` or `var(--app-*)`.
- **Typography:** Use `system-ui, -apple-system, sans-serif` for UI text and `ui-monospace, monospace` with `font-variant-numeric: tabular-nums` for numbers. Keep body text at `14px` and minimum labels (including SVG `<text>`) at `12px`.
- **Dual canvas theme sync:** Read resolved colors via `getComputedStyle(document.documentElement)` inside `draw()`. Check the host token first, then the `--ui-*` fallback. Redraw on standard `window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', draw)`. Also attach `window.addEventListener('themechange', draw)` as an optional hook for hosts that dispatch it.

## Layout & Responsiveness

- **Mobile to desktop:** Support viewports from `360px` to desktop without horizontal page overflow. Use fluid widths (`width: 100%`, `min-width: 0`), `flex-wrap`, and CSS Grid that collapses to 1 column below `640px`.
- **No viewport height traps:** Never use `100vh` or `height: 100%` on top-level containers so embedded preview panes do not collapse. Use padding and natural document flow instead.
- **No nested scroll traps:** Avoid fixed-height `overflow-y: auto` containers inside compact widgets.
- **Readable visuals:** Size SVG and `<canvas>` elements to container width with `ResizeObserver` or responsive `viewBox`.

## Interactive Polish

- **Crisp HiDPI canvas rendering:** Scale `<canvas>` backing stores by `window.devicePixelRatio` and apply `ctx.setTransform(dpr, 0, 0, dpr, 0, 0)` on resize and draw.
- **Direct inspection:** Provide hover and touch tooltips or a synchronized live readout panel on charts and diagrams so users can inspect exact values.
- **Preset scenarios:** Include 2 to 3 one-click preset buttons that load contrasting parameter regimes (for example, calm vs. stressed conditions) so users can see the core insight immediately.
- **Simulation controls:** For animations or step-based models, provide Play/Pause, Step, and Reset controls alongside parameter sliders.
- **Accessible controls:** Pair every input with a visible `<label>`, keep controls keyboard-focusable, and add `aria-label` descriptions to canvases and charts.

## Edge Cases & Verification

- **Ambiguous requests:** Choose sensible defaults and expose them through sliders or preset buttons.
- **Requests naming external CDN libraries:** Keep zero external dependencies. Rebuild the visualization inline with `<canvas>` or SVG.
- **Plain prose or static diagram requests:** Return prose or static Markdown instead of HTML.
- **Pre-delivery checks:** Confirm the file contains zero external URLs, valid inline JavaScript syntax, and no `100vh` top-level container traps. Check responsiveness at `360px` width and readability in both light and dark modes.
