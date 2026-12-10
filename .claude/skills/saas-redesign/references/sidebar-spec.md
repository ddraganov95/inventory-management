# Sidebar layout spec

Replaces a top navigation bar with a left vertical sidebar. Token names refer to `tokens.md`.

## Structure

```
<div class="app-shell">                 // CSS grid: sidebar | main
  <AppSidebar />                        // <aside> with <nav>
  <div class="app-main">
    <AppTopBar />                       // slim bar: menu button (mobile), page-level actions, filters
    <main class="app-content">          // scrollable, max-width + gutter from tokens
      <router-view />
    </main>
  </div>
</div>
```

```css
.app-shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr);
  min-height: 100vh;
  transition: grid-template-columns var(--transition-base);
}
.app-shell.is-collapsed {
  grid-template-columns: var(--sidebar-width-collapsed) minmax(0, 1fr);
}
.app-main { min-width: 0; display: flex; flex-direction: column; }
.app-content {
  max-width: var(--content-max-width);
  width: 100%;
  margin-inline: auto;
  padding: var(--space-6) var(--content-gutter);
}
```

## Sidebar

- Width: `--sidebar-width` (expanded) and `--sidebar-width-collapsed` (icon rail).
- Background `--surface`, right border `1px solid var(--border)`. Sticky: `position: sticky; top: 0; height: 100vh; overflow-y: auto`.
- Sections, top to bottom:
  1. **Brand**: logo or app name, height matches `--topbar-height`.
  2. **Nav groups**: optional group labels (`--text-xs`, uppercase, `--text-muted`). Items are `<router-link>` with an icon and a label.
  3. **Footer**: language switcher and profile menu. Stacked vertically when expanded; icon-only when collapsed.
- Nav item: height about 36px, padding `var(--space-2) var(--space-3)`, radius `--radius-sm`, gap `--space-3` between icon and label, font `--text-sm` weight 500.
- Default item text `--text-muted`; hover background `--surface-muted` and text `--text`.
- Active item (`.router-link-active` or `aria-current="page"`): background `--primary-soft`, text `--primary`, optional 3px left indicator in `--primary`.
- Icons: inline SVG, 20px, `stroke="currentColor"`. No emoji.

## Collapse behavior

- A toggle button in the sidebar header (or the top bar) switches `is-collapsed` on the shell.
- Store the state in `localStorage` under an app-specific key, read it at startup, and default to expanded.
- Collapsed: hide labels and group headings, center icons, and show a `title` or tooltip with the label. Keep the labels in the accessible name (`aria-label`) so screen readers still announce them.
- Transition only `grid-template-columns` and respect `prefers-reduced-motion` (disable the transition).

## Mobile drawer (below about 900px)

- The grid becomes one column. The sidebar is `position: fixed`, `transform: translateX(-100%)` when closed, and `z-index: var(--z-sidebar)`.
- A menu button in the top bar opens it. Open state sets `translateX(0)` and shows a backdrop (`--z-overlay`, semi-transparent `--text` color).
- Close on: backdrop click, Esc key, route change, or a nav link click.
- Lock body scroll while open (`overflow: hidden` on `body`). Restore on close.
- Move focus into the drawer on open and return focus to the menu button on close.
- Collapsed-rail state is ignored below the breakpoint. The drawer always shows full labels.

## Accessibility

- `<aside>` wraps a `<nav aria-label="Main">`.
- Active link gets `aria-current="page"`.
- Icon-only buttons have `aria-label`. The collapse toggle uses `aria-expanded` and `aria-controls`.
- Every focusable element shows `--focus-ring` on `:focus-visible`.
- Tab order: brand, nav, footer, then the main content.

## Top bar

- Height `--topbar-height`, background `--surface`, bottom border `--border`, sticky, `z-index: var(--z-topbar)`.
- Left: menu button (mobile only) and optional page title or breadcrumb.
- Right: global filters or page actions, then any utility controls not placed in the sidebar footer.
- If the filter set is wide, let it wrap to a second row inside the top bar, or move it into a collapsible row under the header. Do not let it overflow horizontally.

## Migration notes

- Keep the router and route paths unchanged. Only the shell changes.
- Build the sidebar from the same nav definition the top nav used, so labels and routes stay in one place.
- Remove the old top-nav styles only after the new shell passes the verification checklist, so the diff is easy to review.
