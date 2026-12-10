# Design tokens

Define these on `:root` in the app's global stylesheet (for example `App.vue`'s global block, or a `styles/tokens.css` file imported once). Components use semantic names only.

Seed palette: neutral slate with a single blue primary. Replace the seed values to rebrand; keep the semantic names.

## Light theme (default)

```css
:root {
  /* Surfaces */
  --bg: #f8fafc;             /* app background */
  --surface: #ffffff;        /* cards, top bar, sidebar */
  --surface-muted: #f1f5f9;  /* table headers, filter bar, hover rows */
  --surface-sunken: #e2e8f0; /* inputs' inner tracks, dividers on muted bg */

  /* Text */
  --text: #0f172a;           /* headings, primary text */
  --text-body: #1e293b;      /* body copy */
  --text-muted: #64748b;     /* labels, helper text */
  --text-subtle: #94a3b8;    /* placeholders, disabled */

  /* Borders */
  --border: #e2e8f0;
  --border-strong: #cbd5e1;  /* input borders */

  /* Brand / interactive */
  --primary: #2563eb;
  --primary-hover: #1d4ed8;
  --primary-soft: #eff6ff;   /* active nav background, selected rows */
  --focus-ring: 0 0 0 3px rgba(37, 99, 235, 0.35);

  /* Status (pair each with a soft background) */
  --success: #059669;
  --success-soft: #d1fae5;
  --success-text: #065f46;
  --warning: #ea580c;
  --warning-soft: #ffedd5;
  --warning-text: #9a3412;
  --danger: #dc2626;
  --danger-soft: #fee2e2;
  --danger-text: #991b1b;
  --info: #2563eb;
  --info-soft: #dbeafe;
  --info-text: #1e40af;

  /* Spacing (4px base) */
  --space-1: 0.25rem;  /* 4px */
  --space-2: 0.5rem;   /* 8px */
  --space-3: 0.75rem;  /* 12px */
  --space-4: 1rem;     /* 16px */
  --space-5: 1.25rem;  /* 20px */
  --space-6: 1.5rem;   /* 24px */
  --space-8: 2rem;     /* 32px */
  --space-10: 2.5rem;  /* 40px */

  /* Layout */
  --sidebar-width: 248px;
  --sidebar-width-collapsed: 72px;
  --topbar-height: 64px;
  --content-max-width: 1440px;
  --content-gutter: var(--space-8);

  /* Radius */
  --radius-sm: 6px;   /* controls, badges */
  --radius-md: 10px;  /* cards, dropdowns */
  --radius-lg: 14px;  /* modals */
  --radius-pill: 999px;

  /* Elevation */
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);
  --shadow-lg: 0 12px 32px rgba(15, 23, 42, 0.16);

  /* Type */
  --font-sans: 'Inter', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
  --text-xs: 0.75rem;    /* 12px */
  --text-sm: 0.875rem;   /* 14px */
  --text-base: 0.938rem; /* 15px */
  --text-lg: 1.125rem;   /* 18px */
  --text-xl: 1.5rem;     /* 24px */
  --text-2xl: 1.875rem;  /* 30px */
  --leading-tight: 1.25;
  --leading-normal: 1.5;

  /* Motion */
  --transition-fast: 120ms ease;
  --transition-base: 200ms ease;

  /* Stacking order */
  --z-sidebar: 40;
  --z-topbar: 30;
  --z-dropdown: 50;
  --z-overlay: 60;
  --z-modal: 70;
}
```

## Dark theme (override block, not active by default)

```css
[data-theme="dark"] {
  --bg: #0b1120;
  --surface: #111827;
  --surface-muted: #1e293b;
  --surface-sunken: #0f172a;

  --text: #f8fafc;
  --text-body: #e2e8f0;
  --text-muted: #94a3b8;
  --text-subtle: #64748b;

  --border: #1e293b;
  --border-strong: #334155;

  --primary: #3b82f6;
  --primary-hover: #60a5fa;
  --primary-soft: rgba(59, 130, 246, 0.15);

  --success-soft: rgba(5, 150, 105, 0.18);
  --success-text: #6ee7b7;
  --warning-soft: rgba(234, 88, 12, 0.18);
  --warning-text: #fdba74;
  --danger-soft: rgba(220, 38, 38, 0.18);
  --danger-text: #fca5a5;
  --info-soft: rgba(37, 99, 235, 0.2);
  --info-text: #93c5fd;

  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.4);
  --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.45);
}
```

## Usage rules

- Components reference `var(--surface)`, `var(--text)`, and so on. Never reference palette values like `#2563eb` directly in components.
- Spacing comes from `--space-*`. A new spacing value means adding a token, not a one-off `13px`.
- Status colors are for meaning only (success, warning, danger, info). Do not use them as decoration.
- Use one radius per component type: controls `--radius-sm`, cards `--radius-md`, modals `--radius-lg`.
- Badges and pills use the soft background with the matching `-text` color, never full-strength fills.
- Apply `--focus-ring` on `:focus-visible` for every interactive element, including nav links.
