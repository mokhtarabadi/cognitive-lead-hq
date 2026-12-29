---
name: Cognitive Lead Console
colors:
  background: "#0B0E14"
  surface: "#141A23"
  surfaceRaised: "#1B2430"
  border: "#263141"
  text: "#E6EBF2"
  textMuted: "#8C99AB"
  accent: "#5EEAD4"
  accentInk: "#04211D"
  success: "#34D399"
  warning: "#FBBF24"
  danger: "#F87171"
  info: "#7DD3FC"
---

# Design System: Cognitive Lead Console

## 1. Visual Theme & Atmosphere

A quiet instrument panel. The interface is dark, flat, and deliberately low-chroma: near-black slate surfaces, hairline borders, and a single mint accent that only appears where action or state lives. Nothing glows, nothing floats; depth comes from one step of surface lightness, never from stacked shadows. The mood is a terminal that learned typography — precise, calm, and dense enough to show 330 tasks without the page turning into a wall.

Density is a feature, not an accident. Rows are 32px, the grid is 8px, and vertical rhythm is tight because the reader is scanning status, not reading prose. Mono type carries every identifier, path, byte count, and diff line, so machine data is visually separable from human text at a glance. The result should feel like a tool built by someone who reads their own logs.

## 2. Color Palette & Roles

Semantic tokens only. Components never hard-code hex; they reference these names.

### Primary Foundation

- **Void** `#0B0E14` (`--bg`) — page background, input backgrounds, code blocks.
- **Panel** `#141A23` (`--surface`) — cards, lanes, modal body, table headers.
- **Panel Raised** `#1B2430` (`--surface-raised`) — hover, sticky headers over scroll, secondary buttons.
- **Hairline** `#263141` (`--border`) — every 1px border and divider. No other border color exists.

### Accent & Interactive

- **Signal Mint** `#5EEAD4` (`--accent`) — primary action, focus ring, active tab underline, selected state. One accent, used sparingly.
- **Ink on Mint** `#04211D` (`--accent-ink`) — text and icons sitting on the accent fill.

### Typography & Text Hierarchy

- **Chalk** `#E6EBF2` (`--text`) — primary text.
- **Ash** `#8C99AB` (`--text-muted`) — labels, metadata, counts, placeholders.

### Functional States

- **Pass** `#34D399` (`--success`) — QA passed, closed, healthy.
- **Hold** `#FBBF24` (`--warning`) — pending review, quota near, truncated output.
- **Break** `#F87171` (`--danger`) — rejected, forbidden, destructive.
- **Note** `#7DD3FC` (`--info`) — in-progress, neutral notice.

State colors appear as text and 1px borders on a 10% tint of themselves, never as a saturated fill.

### Light Theme (`[data-bs-theme="light"]`) & Responsive Breakpoints

All surfaces support both `[data-bs-theme="dark"]` (above) and `[data-bs-theme="light"]` via `--gd-*` tokens (never hardcoded hex in components):

- **Paper** `#F6F8FB` (`--gd-bg`), **Surface** `#FFFFFF` (`--gd-surface`), **Raised** `#EEF2F7` (`--gd-raised`), **Border** `#D0D8E2` (`--gd-border`).
- **Ink** `#111827` (`--gd-text`), **Slate Muted** `#4B5563` (`--gd-muted`), **Accent Teal** `#0F766E` (`--gd-accent`), **Accent Hover** `#115E59` (`--gd-accent-hover`), **Accent Ink** `#FFFFFF` (`--gd-accent-ink`).
- **States (WCAG AA >= 4.5:1):** `--gd-success` `#047857`, `--gd-warning` `#B45309`, `--gd-danger` `#B91C1C`, `--gd-info` `#0369A1`.
- **Responsive Breakpoints:** `<= 859px` collapses sidebars into a slide-over drawer (`min(85vw, 300px)`) with backdrop; `<= 520px` compacts header controls, uses `16px` composer input font-size to prevent mobile zoom, respects `env(safe-area-inset-bottom)`, and keeps all interactive targets `>= 24x24px`.

#### Web Shell Light xterm.js ANSI Palette

Web Shell terminal (`xterm.js`) Light mode uses these exact WCAG AA tokens (Dark mode keeps the existing Graphite Desk terminal theme in `scripts/web-shell.sh`):

- `background` `#F6F8FB`, `foreground` `#111827`, `cursor` `#0F766E`, `cursorAccent` `#FFFFFF`, `selectionBackground` `#CBD5E1`.
- ANSI normal: `black` `#111827`, `red` `#B91C1C`, `green` `#047857`, `yellow` `#B45309`, `blue` `#0369A1`, `magenta` `#7E22CE`, `cyan` `#0F766E`, `white` `#4B5563`.
- ANSI bright: `brightBlack` `#64748B`, `brightRed` `#DC2626`, `brightGreen` `#059669`, `brightYellow` `#92400E`, `brightBlue` `#0284C7`, `brightMagenta` `#9333EA`, `brightCyan` `#0D9488`, `brightWhite` `#1F2937`.

## 3. Typography Rules

### Hierarchy & Weights

- **UI family:** `"Inter", "Vazirmatn", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif` — Latin prose/UI (`Inter`) with Persian/Arabic RTL fallback (`Vazirmatn`) and system fallbacks.
- **Data family:** `"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace` — ids, paths, diffs, counts, timestamps, code.
- **Display / H1:** `22px` / `700` / `1.25` — page and workbench titles.
- **Section / H2:** `17.5px` / `600` / `1.3` — section headers.
- **Body (Chat & UI):** `15.5px` / `400` / `1.6` — default prose and chat messages (scaled by user `--bv-font-scale`, default `1.0`, range `0.85..1.35`, step `0.05`, persisted in `bv_font_scale_v1`).
- **Body Small (Helper / Meta / Status):** `13.5px` / `400` / `1.45` — table cells, lane rows, status hints, timestamps.
- **Label / Chip / Action Button:** `12.5px` (`12px` hard minimum floor — never `10–11px`) / `600` / `1.3` — table headers, chips, field labels, message actions.
- **Mono / Code / File Preview:** `14px` / `400` / `1.55` — identifiers, hashes, diff lines, code blocks, file previews.
- **Web Shell Terminal & Chrome:** Desktop default `16px` (`WEB_SHELL_FONT_SIZE`), mobile portrait default `14px`, mobile landscape default `15px`, runtime user zoom `10..28px` persisted in `clws_font_size_v1`; Web Shell chrome (`sidebar`, `filelinks`, `notify`) unified at `14px` base / `13px` secondary / `12px` badge floor / `13.5px` mono file preview.

Weights are 400, 500, 600, 700 only. No 800+, no italics except empty-state copy.

- **Webfont loading:** Google Fonts v2 CDN (`Inter`, `Vazirmatn`, `JetBrains Mono`, `display=swap`) across Brain ACP Chat, Prompt Composer, Planner, and Web Shell. Pinned CDN links only; zero vendored third-party font binaries.

### CSS Custom Properties (Typography Scale)

```css
:root {
  --bv-font-scale: 1;
  --bv-text-xs: calc(12.5px * var(--bv-font-scale, 1));
  --bv-text-sm: calc(13.5px * var(--bv-font-scale, 1));
  --bv-text-base: calc(15.5px * var(--bv-font-scale, 1));
  --bv-text-lg: calc(17.5px * var(--bv-font-scale, 1));
  --bv-text-mono: calc(14px * var(--bv-font-scale, 1));
}
```

### Spacing Principles

Line-height is `1.25` for display headings, `1.3` for section headings, `1.6` for chat body prose, and `1.55` for mono code blocks. Paragraphs inside task bodies get 6px above and below; list items 2px. Text never sits closer than 4px to a border. Interactive targets are at least `24x24px` (`28px+` desktop buttons preferred) and `44x44px` on coarse touch pointers (`@media (pointer: coarse)`).

## 4. Component Stylings

### Implementation baseline — Bootstrap 5.3.3 & Bootstrap Icons 1.11.3 (pinned jsDelivr CDN + SRI)

Surfaces load Bootstrap 5.3.3 CSS and `bootstrap-icons@1.11.3` CSS (`https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css`, SHA-384 SRI `sha384-XGjxtQfXaH2tnPFa9x+ruJTuLE3Aa6LhHSWRr1XeTyhezb4abCG4ccI5AkVDxqC+`, zero JS execution) from pinned jsDelivr CDN with verified SHA-384 SRI (`crossorigin="anonymous"`) alongside Google Fonts v2 CDN (`Inter`, `Vazirmatn`, `JetBrains Mono`) and local `theme.css`. Third-party scripts load from pinned jsDelivr URLs with SRI. No build step and no node toolchain. Zero vendored third-party CSS/font/JS/PNG files in `vendor/` directories. `theme.css` maps the palette above onto Bootstrap's variables (`--bs-body-bg`, `--bs-border-color`, `--bs-primary`, `--bs-border-radius*`, `--bs-focus-ring-color`, `--bs-font-monospace`) and adds the few primitives Bootstrap lacks: `.chip`, `.page`, `.label`, `.gd-dialog`, `.mono`. Components below therefore name the Bootstrap class where one exists; only what Bootstrap has no equivalent for is a thin custom layer on the same tokens. A screen that needs a class outside this set is a design change, not an implementation detail.

### Buttons & Icon-Only Chrome Controls

- `btn btn-primary` — accent fill, ink text, radius 6, height 32 (`btn-sm` inside cards).
- `btn btn-outline-secondary` — hairline border, transparent fill, hover raises the surface.
- `btn btn-outline-danger` — danger text and border, 12% danger fill on hover only.
- Ghost actions are `btn btn-outline-secondary` without a fill; text links carry no underline until hover.
- Transitions 120ms `ease-out` on background, border, color; `btn` never transforms.
- **Icon-Only Chrome Buttons (`.btn-icon-only` / `.clws-icon-btn`):** Compact `32x32px` desktop (`44x44px` on coarse touch pointers / `<= 859px`), centered flex, `line-height: 1`, `font-size: 1rem` icon glyph, visible `2px solid var(--gd-accent)` `:focus-visible` outline. Every icon button carries `<i class="bi bi-..." aria-hidden="true"></i>` + `<span class="sr-only">Label</span>` (`.clws-sr-only` in Web Shell) + `aria-label` + `title` so screen readers, keyboard users, and existing `textContent` contracts stay intact. Visible text is kept only on auth form submit, notification consent dialog actions, literal mobile terminal keycaps, and live `100%` / `Auto` font-size readouts.

### Cards & Lanes

- Radius 8px, 1px `--border`, `--surface` fill, 16px padding, no shadow.
- Lane card header: 11px uppercase label, count in mono inside a radius-4 chip on `--surface-raised`.
- Lane body scrolls internally: `max-height: calc(100vh - 280px)`, sticky header painted on `--surface` (opaque, never translucent) with 1px bottom border.
- Task row: 32px, 13px, hover `--surface-raised`, focus ring 2px `--accent` offset 1px, border-bottom `--border`. Identifier in mono, weight 600.

### Navigation

- Top bar: `--bg`, 1px bottom border, 56px tall, title 20px/600, status chip right-aligned.
- Tabs: 32px, 13px/500, active = `--text` with 2px `--accent` underline; inactive `--text-muted`, hover `--text`.
- Project switcher: select styled as a secondary button; never a native-looking control.

### Inputs & Forms

- `form-control` / `form-select` on the page background, 1px border, radius 6px, 13px mono for long-text surfaces and 14px sans for short fields.
- Focus: 3px accent ring at 35% (`--bs-focus-ring-color`), no layout shift.
- Labels use `.form-label` (12px muted); placeholders are muted. Errors are 12px danger text under the field.
- Textareas are resizable vertically only.

### Domain-Specific Components

- **Preset chips (Composer):** radius 6px, 1px `--border`, `--surface-raised`; each preset may carry its semantic tint at 10% background with matching text, but chips never use rainbow pastels — at most four tints (info, success, warning, danger) plus neutral.
- **Diff block (Planner modal):** `--bg` panel, 1px `--border`, mono 12.5px, `+` lines `--success` at 12% background, `-` lines `--danger` at 12%, hunk headers `--info`. Horizontal scroll, never wrap.
- **Status chip:** 11px/600 uppercase, 1px border, text color = state, background = 10% of state.
- **Task modal:** radius 12px, `--surface`, max width 1000px, 92vh ceiling, overlay `rgba(4,7,12,0.72)`, sticky header with title 16px/600 and a mono id·lane meta line.

### Brain Review Workbench (Chat Surface)

The workbench is the same instrument panel used as a chat. Tokens stay `--bg`, `--surface`, `--surface-raised`, `--border`, `--text`, `--text-muted`, `--accent`, `--accent-ink`, and the four state colors. Mono is reserved for runner names, ids, and code.

- **Three-zone shell:** 56px top bar on `--surface` with a 1px `--border`. Left session sidebar is 260px on `--surface` with a 1px divider. The center transcript is a fluid column with an 820px readable measure and a composer docked on `--bg`. The review drawer is 320px on `--surface` and collapses. Under 960px the shell becomes one column.
- **Session rows:** at least 40px tall, 44px on a coarse pointer. The title is 13px `--text`. The runner badge is 11px mono `--text-muted`. Hover lifts the row to `--surface-raised`. The active row keeps that fill and adds a 2px `--accent` leading border. Rename is a ghost control, visible on hover and focus, and always reachable from the keyboard.
- **User bubble:** right aligned, max 78% of the measure, `--surface-raised` fill, 1px `--border`, radius `12px 12px 4px 12px`, padding `12px 14px`. The header reads "You" in 11px uppercase `--text-muted`.
- **Assistant bubble:** left aligned, full 820px measure, `--surface` fill, 1px `--border`, radius `12px 12px 12px 4px`, padding `14px 16px`. The header reads "Brain" plus a mono runner chip. Prose is 14px at 1.5 line height. OpenUI, Mermaid, and Hands XML cards sit on `--bg` with a 1px `--border` and a compact action row: Quote Block, Copy XML, View Source.
- **Composer dock:** pinned to the bottom of the center column on `--bg`, 1px top `--border`. The box is `--surface`, radius 8px, and the focus ring is `--accent`. The textarea grows vertically. A quiet hint says Ctrl+Enter or Cmd+Enter. Send is the mint primary button. Stop Stream is a danger outline while a reply is streaming. Status is `aria-live="polite"`.
- **Empty states and dialogs:** centered, 20px vertical padding, italic `--text-muted`. First-run copy is distinct from an open chat with no turns, and from an empty review queue. Rename and Import saved chat use `.gd-dialog`. Import picks agy, OpenCode, or Grok, then a sticky search field, a live match count, a `--success` Idle chip, and a `--warning` Active chip. Continue is disabled while a conversation is in use.
- **Quota pane:** the review drawer leads with Model and quota. Native progress bars use `accent-color` from `--accent`. Model and variant selects sit above them. One button applies the choice to this chat. The other applies it to every chat on that runner. The pane states the token totals and says when a CLI did not report a context window.

### Unified Shell Chrome (Brain ACP Chat & Web Shell)

- **Sidebar rail:** `260px` desktop sidebar on `--gd-surface`; `<= 859px` collapses into a `min(85vw, 300px)` slide-over drawer with `rgba(4,7,12,0.72)` backdrop.
- **Right utility rail:** `52px` desktop rail (`#utility-rail`) on `--gd-surface` with a `1px solid var(--gd-border)` leading divider holding icon-only workspace controls (`#btn-focus-mode`, `#btn-fullscreen-toggle`, vertical font zoom, `#btn-notify-settings`, `#btn-theme-toggle`, `#btn-install-app`, bottom-pinned `#btn-logout`), collapsible via `#btn-toolbar-toggle` / `Alt+Shift+T` (`bv_right_rail_collapsed`); `<= 859px` collapses into a `64px` end-edge slide-over rail over `rgba(4,7,12,0.72)` backdrop, mutually exclusive with the left sidebar drawer.
- **Wide chat & Markdown canvas:** `--bv-chat-max-width: 1160px` default and `--bv-focus-max-width: 1320px` in Focus Mode with trimmed outer viewport padding (`0.65rem 0.9rem` desktop, `0.5rem 0.55rem` `<= 859px`) and `scroll-padding-top` (`3.25rem` desktop / `4.5rem` coarse touch) so focused elements stay unobstructed beneath `#focus-restore-bar`.
- **Active row:** 2px `solid var(--gd-accent)` leading border on the active session/window/pane row; hover lifts to `--gd-raised`.
- **Focus Mode:** `Alt+Shift+F` toggles Focus Mode (hide sidebar/chrome; terminal/chat fills viewport). `Escape` exits Focus Mode in Brain ACP Chat; in Web Shell `Escape` closes drawer only (never steals TUI `Escape`).
- **RTL Reader:** `Alt+Shift+R` toggles the Web Shell RTL / BiDi reading drawer (`#clws-rtl-reader`). `Escape` closes that drawer only while it is open.
- **Theme toggle:** `Alt+Shift+L` toggles Light/Dark and persists preference (`bv_theme` in Brain ACP Chat, `web-shell-theme` in Web Shell).
- **Restore bar:** floating pill Focus Restore Bar (`Show controls`, `Fullscreen` / `Exit FS`) remains reachable while focused/fullscreen.
- **Minimal message actions:** compact message action buttons (`Copy`, `Copy fences`, `Expand all` / `Collapse all`, user `Copy` / `Reuse`, `HH:MM` tabular-nums timestamp) using `--gd-*` tokens; no bloated chrome.
- **Auto-RTL prose:** Persian/Arabic/RTL prose uses `dir="rtl"` with `Vazirmatn` prioritized for readable text shaping. Code blocks, inline code, XML, diffs, timestamps, Mermaid, and technical tokens remain strict `dir="ltr"` with `unicode-bidi: isolate` so mixed-language chat renders cleanly.

### 4-State UI Matrix & WCAG 2.2 AA Contracts

Both the **Multi-Voice Composer Tray** (`brain-viewer`) and the **Web Shell Reconnect Banner** (`web-shell`) MUST use existing semantic tokens (`--gd-surface`, `--gd-raised`, `--gd-border`, `--gd-text`, `--gd-muted`, `--gd-accent`, `--gd-success`, `--gd-warning`, `--gd-danger`, `--gd-info`), `>=24x24px` interactive targets (`44px` on coarse touch), visible `:focus-visible` outlines, and `aria-live="polite"` status announcements.

| Surface | Empty / Idle | Loading / Active | Error | Success |
| --- | --- | --- | --- | --- |
| **Multi-Voice Composer Tray** (`#voice-tray`, `#voice-clips-list`) | Tray hidden; `#btn-record-voice` ready (`--gd-muted` icon, badge hidden). | Recording/requesting/sending: `--gd-danger` dot + `--gd-text` status + tabular-nums timer; `#voice-clips-list` shows active clip count (up to 4). | Inline `--gd-danger` border/text message; queued clips and `blob:` URLs stay preserved for Retry or Download. | Clips ready (`--gd-surface`/`--gd-raised`): single clip mirrors `#voice-preview-audio` + Download; 2–4 clips list rows with `<audio>`, Download, and Remove. |
| **Web Shell Reconnect Banner** (`#web-shell-reconnect-banner`) | Hidden while WebSocket is `OPEN` and steady (`#web-shell-conn-dot` `--gd-success`). | `reconnecting` / `offline`: floating pill (`--gd-raised`, `--gd-warning` border) with attempt/countdown text, `Retry now`, and `Reload`. | `auth_required` / `failed`: `--gd-danger` border with clear action copy (`Reload` or `Retry now` + `Reload`). | Transient `Reconnected` notice (`--gd-success` border, auto-hides after `2s`) while syncing sidebar dot and tmux tree. |
| **Web Shell RTL Reader** (`#clws-rtl-reader`, `#web-shell-rtl-reader-btn`) | Drawer hidden; sidebar button `aria-pressed="false"`. | Open drawer shows viewport or selection text, `dir` per paragraph, and isolated LTR code tokens. | Clipboard or buffer failure writes `--gd-danger` text to `#clws-rtl-reader-status` and keeps the drawer open. | Copy success writes a polite status and leaves the drawer open until Close or `Escape`. |
| **Icon Toolbars** (`.btn-icon-only`, `.clws-icon-btn`) | Hairline `--gd-border`, `--gd-muted`/`--gd-text` glyph, `aria-label` + `title` + `.sr-only` text. | Pressed/active (`aria-pressed="true"` / `.is-active`): `--gd-accent` border/text; recording mic uses `--gd-danger`. | Disabled/unavailable: `opacity: 0.45`, `cursor: not-allowed`; copy error swaps icon to `bi-exclamation-triangle`. | Transient confirmation swaps glyph (`bi-check2` / `bi-clipboard-check`) without shifting button width. |
| **Install App Button** (`#btn-install-app`, `#web-shell-install-app`) | Hidden when already `display-mode: standalone` or before `beforeinstallprompt` fires. | Prompt in flight: button disabled (single-flight re-entrancy guard) while awaiting `userChoice`. | Dismissed or unavailable: button hides cleanly with zero thrown errors. | `accepted` / `appinstalled`: button hides and announces installation via polite live region. |
| **Project & Relay Strip** (`#relay-status-bar`, `#relay-popover`) | `--gd-surface` pill (`Manual · Unbound`) + compact `.btn-icon-only` `bi-link-45deg` bind trigger (`32x32px` desktop / `44x44px` coarse touch). | `--gd-info` / `--gd-accent` pill (`<project_slug> · <mode>`) while a turn or export runs. | `--gd-danger` border/text naming invalid project root, binding conflict (`409`), or blocked gate while preserving manual XML copy. | `--gd-warning` gate highlight (`Plan ready`, `Clarification needed`, `PO closure pending`) paired with a gate-specific polite live announcement and browser notification. |
| **Send to Hands Action** (`.btn-relay-export` on XML cards) | Shown on assistant cards with `xml_count > 0` in bound sessions (`bi-send-arrow-up` + `.sr-only` `"Send to Hands"`). | Disabled with `aria-busy="true"` while `POST /api/sessions/{id}/relay/export` runs. | `--gd-danger` inline status showing exact `409`/`403` gate or path reason; XML copy stays active. | Swaps icon to `bi-check2` (`Exported`) and copies the 1-line `tasks/.relay/inbox/<id>.xml` trigger pointer to clipboard. |
| **Relay Pause and tmux Driver** (`#btn-relay-pause`, `#relay-paused-badge`, `#relay-driver-select`, `#relay-tmux-window`, `#relay-delivery-badge`, `#relay-working-badge`, `?v=21`) | Pause button hidden while unbound. Driver defaults to inbox. Window defaults to `hands`. | Bound session shows icon-only pause (`bi-pause-circle`, `aria-pressed="false"`, `>=24x24px`, visible `:focus-visible`). | Paused badge uses `--gd-warning` on `--gd-raised` and reads `Paused` or `Paused · <reason>` via `textContent`. Pressed pause uses `--gd-danger` and `bi-play-circle`. tmux fallback surfaces `tmux_warning` inline and keeps XML copy active. | Resume clears the badge, restores `aria-pressed="false"`, and announces the new relay state through the polite live region. |
| **Right Utility Rail & Wide Chat Canvas** (`#utility-rail`, `#btn-toolbar-toggle`, `#feed`, `?v=22`) | Desktop rail expanded on `--gd-surface` with `--gd-border` divider; `#btn-toolbar-toggle` `aria-expanded="true"`. Mobile rail off-canvas, `inert`, `aria-hidden="true"`. Chat canvas `--bv-chat-max-width` `1160px`. | Toggle collapses or opens the rail; Focus Mode hides the rail and widens the canvas to `--bv-focus-max-width` `1320px` with `#focus-restore-bar` reachable. | Storage write failure still toggles the rail in memory. Escape closes an open mobile rail before the sidebar drawer. | Collapse, expand, and Focus Mode announce through the polite live region using `--gd-text` / `--gd-muted` only. |

### Graphite Desk App Icons & Dual Installable PWA

- **Brain ACP Chat** (`id: "/?app=brain-acp-chat"`, `name: "Brain ACP Chat"`, `short_name: "Brain Chat"`): `#0b0e14` canvas, `#141a23`/`#263141` frame, `#5eead4` neural/chat spark emblem, `#e6ebf2` accent nodes.
- **Web Shell** (`id: "/?app=cognitive-web-shell"`, `name: "Cognitive Lead Web Shell"`, `short_name: "Web Shell"`): `#0b0e14` canvas, `#263141` border, `#5eead4` `>` prompt chevron, `#e6ebf2` `_` cursor bar.
- Both surfaces generate icons deterministically via pure Python stdlib (`struct` + `zlib`, zero committed binaries): `180x180` (`apple-touch-icon`), `192x192` (`any`), `512x512` (`any`), `512x512` (`maskable` with full-bleed `#0b0e14` background and 20% safe-zone inset), plus scalable `icon.svg`. Service workers remain zero-cache notification workers only (zero `fetch` handlers).

## 5. Layout Principles

### Grid & Structure

- 8px base grid; 4px allowed only for icon-to-text gaps.
- Planner content width 1200px, Composer 960px, both centered with 24px page padding (16px under 640px). Brain Review Workbench keeps an 820px transcript measure inside the three-zone shell.
- Lane grid: `repeat(auto-fit, minmax(240px, 1fr))`, gap 16px.
- Sections separated by 24px, subsections by 12px. Dividers are 1px `--border`, never shadows.

### Whitespace Strategy

Dense but breathable: 16px card padding, 8px between rows, 12px between a label and its control. Page top padding 24px, bottom 32px. Empty states get 20px vertical padding and italic `--text-muted` text.

### Alignment & Visual Balance

Text is left-aligned; numeric columns are right-aligned with tabular figures. Labels sit above controls, never beside them on narrow widths. Icons are 16px, stroke 1.5, optically centered — no decorative illustration.

### Responsive Behavior & Touch

Collapse lane grid to a single column under 720px; lane max-height becomes 60vh there. Minimum touch target 44px on coarse pointers (buttons grow, row height stays 40px). Focus rings must remain visible on dark and light OS themes. Honor `prefers-reduced-motion`: transitions off, state changes instant.

## 6. Design System Notes for Stitch Generation

### Language to Use

"Dark slate instrument panel, near-black background, flat surfaces separated by hairline borders, one mint accent used only for action and focus, mono type for identifiers and diffs, dense 32px rows, no shadows except the modal, no gradients, no rainbow chips. The Brain Review Workbench is that panel as a chat: 820px transcript, user and assistant bubbles, fixed composer, session sidebar, and a review drawer."

### Color References

- Background: Void `#0B0E14`; panels: `#141A23`; raised: `#1B2430`; borders: `#263141`.
- Text: `#E6EBF2`; muted `#8C99AB`; accent `#5EEAD4` with ink `#04211D`.
- States: success `#34D399`, warning `#FBBF24`, danger `#F87171`, info `#7DD3FC`.

### Component Prompts

- "A kanban lane card on near-black slate: 8px radius, 1px #263141 border, uppercase 11px label with a mono count chip, sticky opaque header, 32px task rows with mono ids, hover lifting the surface one step, no shadow."
- "A full-screen task modal: 12px radius, #141A23 surface, dimmed #04070C overlay, mono meta line id·lane, rendered markdown body, diff lines tinted green and red at low opacity, close button as ghost."
- "A composer form: stacked labelled textareas with 6px radius, one mint primary button, neutral chips with at most four semantic tints, generated markdown pane in mono on the darkest surface."

### Incremental Iteration

Change one token at a time and re-render both surfaces. If a screen needs a color that is not in the palette, the screen is wrong, not the palette. Keep the accent for a single purpose per screen; when two actions compete, the secondary becomes ghost.
