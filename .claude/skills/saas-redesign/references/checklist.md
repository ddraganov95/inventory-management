# Audit and verification checklist

## Audit questions (step 1, read-only)

Shell and navigation
- [ ] Which component renders the top nav, and where are its links defined?
- [ ] Are nav labels translated? Which keys are used, and are any labels hard-coded?
- [ ] Is there a route with a nav link missing a translation key or with a formatting bug (for example a missing space in a template attribute)?
- [ ] How is the active state set: router-driven or manual?

Styling
- [ ] Global or scoped styles? Where is the global block?
- [ ] Do CSS variables already exist? If yes, which ones?
- [ ] Count hard-coded hex colors, px spacing values, and radii (grep the `.vue` and `.css` files).
- [ ] Is a font referenced but never loaded?
- [ ] Which global classes (`.card`, `.badge`, `.stat-card`, `table`, `.page-header`) are used across views?

Shared controls
- [ ] Filter bar: location, state source, and whether it must stay visible on every page.
- [ ] Language switcher and profile menu: positioning and dependencies on the top nav.
- [ ] Modals: z-index values and whether any conflict with a sticky sidebar.

Project rules
- [ ] Read the project's CLAUDE.md or contributing docs for delegation rules, emoji policy, and file locations.
- [ ] Note the test commands and the dev server ports.

## Verification (step 7)

Layout
- [ ] Sidebar renders on the left at 1440px and 1024px.
- [ ] Main content scrolls independently; the sidebar stays in view.
- [ ] Content stays within `--content-max-width` on wide screens with no horizontal scrollbar.
- [ ] Tables and wide filter controls wrap or scroll inside their container, not the page.

Navigation
- [ ] Every route in the router is reachable from the sidebar or deliberately excluded.
- [ ] The active item matches the current route on load, on navigation, and on back/forward.
- [ ] Collapse toggles the rail; the state survives a page reload.
- [ ] Below the breakpoint (375px checked), the drawer opens, traps focus, closes on Esc, backdrop click, and route change.

Consistency
- [ ] Page headers look the same across all pages.
- [ ] Cards, tables, badges, and buttons use the same radius, border, and shadow tokens.
- [ ] Spacing uses the token scale; no new one-off values were added.
- [ ] Status colors appear only where they carry meaning.

Behavior (must be unchanged)
- [ ] Filters still update data on every page that uses them.
- [ ] Language switching still updates all visible labels, including nav.
- [ ] Modals open, close, and trap focus as before.
- [ ] No new console errors or warnings in the browser.

Accessibility
- [ ] Keyboard tab order: brand, nav, footer, content.
- [ ] Focus ring visible on nav links, buttons, and inputs.
- [ ] Icon-only controls have accessible names.
- [ ] Color contrast of nav text and badges meets WCAG AA (4.5:1 for body text).

Project checks
- [ ] Project test suites pass (run the repo's test command).
- [ ] `.vue` changes were made by the delegated agent, if the project requires it.
- [ ] No emoji in the UI.
- [ ] No internal hostnames, private registry URLs, or credentials in the diff.
- [ ] Code review completed; findings addressed or reported.

## Reporting

End with: what changed (files and areas), what was verified and how, what was not verified, and any follow-up items found during the audit.
