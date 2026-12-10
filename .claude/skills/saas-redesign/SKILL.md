---
name: saas-redesign
description: Redesign a Vue 3 app's UI into a modern SaaS interface with a left vertical sidebar, design tokens and consistent spacing. Use when asked to modernize or restyle the UI, replace a top nav with a sidebar, or apply a professional SaaS look.
model: opus
---

# SaaS Redesign (Vue 3)

Turns a Vue 3 app with a top navigation bar into a SaaS-style shell: a left vertical sidebar, a slim top bar, design tokens as CSS variables, and consistent spacing, radius, and typography across pages.

Reference files in this skill:
- `references/tokens.md` - CSS variable set (light and dark), spacing, type, radius, shadow.
- `references/sidebar-spec.md` - sidebar layout, collapse, mobile drawer, accessibility.
- `references/checklist.md` - audit questions and the verification checklist.

Read the reference files you need before the step that uses them.

## Workflow

### 1. Audit (read-only)

Make no edits in this step. Find and record:

- **Shell**: the root component (usually `App.vue`), the router file, and any layout components. Note the top nav markup, its links, and how the active state is set.
- **Navigation source**: whether nav items are hard-coded or derived from the router. Whether labels come from i18n.
- **Styling approach**: global vs scoped styles, whether CSS variables exist, and how many hard-coded hex colors, px spacings, and radii appear (a quick grep is enough).
- **Shared controls**: filter bars, language switchers, profile menus, modals, and the global CSS classes views depend on (for example `.card`, `.badge`, `.stat-card`, table styles).
- **Constraints**: project docs such as `CLAUDE.md`, lint rules, test setup, and supported browsers.

Report findings as a short list, then a proposed change plan that maps each finding to a step below.

### 2. Checkpoint

Present the plan and wait for explicit user approval before editing. Do not start step 3 on your own.

### 3. Tokens

- Add a `:root` block of CSS variables from `references/tokens.md`. Use semantic names (`--surface`, `--text`, `--border`, `--primary`) rather than raw palette names in components.
- Add a `[data-theme="dark"]` override block so a dark theme can be enabled later. Do not switch the app to dark mode unless asked.
- Map existing hex values onto tokens. Do not rewrite every view by hand. Global classes that views already use should read from tokens, so most pages update without edits.
- Make the base font stack real: load the font you name, or drop it from the stack.

### 4. Shell layout

Replace the top nav with a sidebar layout. The full spec is in `references/sidebar-spec.md`. In short:

- Grid shell: `sidebar | (top bar / scrollable main)`.
- Expanded width about 248px; collapsed icon rail about 72px; the state is stored in `localStorage`.
- Brand at top, grouped nav in the middle, profile and language controls in the footer.
- Active item comes from the router (`router-link-active` or `useRoute`), not hand-written path comparisons.
- Below about 900px the sidebar becomes an overlay drawer, opened from a menu button in the top bar.
- Move global filters and other header-level controls into the top bar or a content header. Do not put them in the nav.

Keep the old component names where possible so route and import changes stay small.

### 5. Consistency pass

- Page headers: one component or class with the same title size, subtitle style, and action slot.
- Spacing: use the 4px-based scale from tokens (`--space-1` to `--space-8`). Remove one-off values.
- Cards, tables, badges, inputs, and buttons: same radius, border, and shadow tokens everywhere.
- Content: one max-width and one gutter token for every page.
- Extract a shared primitive only where the same markup appears three or more times. Do not build a component library.
- Icons: inline SVG, no emoji in the UI.

### 6. Project rules

Check the project's own rules before editing `.vue` files:

- If the project requires delegating `.vue` work to a specialist agent (for example `vue-expert` in this repo's CLAUDE.md), delegate creating or significantly modifying `.vue` files to that agent.
- Keep every new user-facing string in the project's i18n files, including nav labels.
- Do not add internal hostnames, private registry URLs, or credentials to files in a public repository.

### 7. Verify

- Run the dev server and check at about 1440px, 1024px, and 375px wide.
- Use browser tooling (Playwright MCP in this repo) to confirm: the sidebar renders; collapse persists after reload; the drawer opens and closes at mobile width; every route renders; the active nav item matches the route; no console errors.
- Confirm filters, language switching, and modals still work.
- Run the project's tests.
- Run a code review on the diff (`code-reviewer` agent, or the project's review command).
- Report what changed, what was checked, and anything skipped. Say plainly if a check did not run.

## Rules

- Audit and plan before editing. Never skip the approval checkpoint.
- Change styling, not behavior: routes, data flow, and API calls stay the same unless the user asks otherwise.
- Prefer tokens over new hard-coded values. If a new value is needed, add it as a token.
- Comment non-obvious CSS decisions (a workaround, a breakpoint choice, a z-index order) with the reason.
