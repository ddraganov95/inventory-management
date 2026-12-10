<template>
  <div
    v-if="overlayOpen"
    class="sidebar-backdrop"
    aria-hidden="true"
    @click="collapseAndRestoreFocus"
  ></div>

  <aside
    id="app-sidebar"
    ref="sidebarEl"
    class="sidebar"
    :class="{ 'is-collapsed': compact, 'is-overlay': overlayOpen }"
    @keydown="onKeydown"
  >
    <div class="sidebar-brand">
      <div class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 8l-9-5-9 5v8l9 5 9-5V8z" />
          <path d="M3.3 7.5L12 12.5l8.7-5" />
          <path d="M12 22V12.5" />
        </svg>
      </div>
      <div v-if="!compact" class="brand-text">
        <span class="brand-name">{{ t('nav.companyName') }}</span>
        <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
      </div>
    </div>

    <nav class="sidebar-nav" :aria-label="t('nav.mainNavigation')">
      <ul>
        <li v-for="item in navItems" :key="item.to">
          <router-link
            :to="item.to"
            class="nav-link"
            :aria-label="compact ? t(item.label) : undefined"
            :title="compact ? t(item.label) : undefined"
            @click="closeOverlay"
          >
            <svg class="nav-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path v-for="(d, i) in item.icon" :key="item.to + i" :d="d" />
            </svg>
            <span v-if="!compact" class="nav-label">{{ t(item.label) }}</span>
          </router-link>
        </li>
      </ul>
    </nav>

    <div class="sidebar-footer">
      <LanguageSwitcher :compact="compact" />
      <ProfileMenu
        :compact="compact"
        @show-profile-details="$emit('show-profile-details')"
        @show-tasks="$emit('show-tasks')"
      />
      <button
        ref="toggleBtn"
        type="button"
        class="nav-link collapse-btn"
        :aria-expanded="String(!compact)"
        aria-controls="app-sidebar"
        :aria-label="compact ? t('nav.expandSidebar') : t('nav.collapseSidebar')"
        :title="compact ? t('nav.expandSidebar') : undefined"
        @click="toggleSidebar"
      >
        <svg class="nav-icon" :class="{ flipped: compact }" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M11 17l-5-5 5-5" />
          <path d="M18 17l-5-5 5-5" />
        </svg>
        <span v-if="!compact" class="nav-label">{{ t('nav.collapseSidebar') }}</span>
      </button>
    </div>
  </aside>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import LanguageSwitcher from './LanguageSwitcher.vue'
import ProfileMenu from './ProfileMenu.vue'
import { useI18n } from '../composables/useI18n'
import { useSidebar } from '../composables/useSidebar'

defineEmits(['show-profile-details', 'show-tasks'])

const { t } = useI18n()
const { overlayOpen, compact, toggleSidebar, closeOverlay } = useSidebar()

// Same nav definition drives labels, routes and icons so they live in one place.
// Icon paths are 24x24 stroke paths.
const navItems = [
  { to: '/', label: 'nav.overview', icon: ['M3 3h7v9H3z', 'M14 3h7v5h-7z', 'M14 12h7v9h-7z', 'M3 16h7v5H3z'] },
  { to: '/inventory', label: 'nav.inventory', icon: ['M21 8l-9-5-9 5v8l9 5 9-5V8z', 'M3.3 7.5L12 12.5l8.7-5', 'M12 22V12.5'] },
  { to: '/orders', label: 'nav.orders', icon: ['M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2', 'M9 3h6v4H9z', 'M9 12h6M9 16h6'] },
  { to: '/spending', label: 'nav.finance', icon: ['M12 2v20', 'M17 6H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6'] },
  { to: '/demand', label: 'nav.demandForecast', icon: ['M3 17l6-6 4 4 8-8', 'M15 7h6v6'] },
  { to: '/restocking', label: 'nav.restocking', icon: ['M21 12a9 9 0 11-3-6.7', 'M21 3v6h-6'] },
  { to: '/reports', label: 'nav.reports', icon: ['M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z', 'M14 2v6h6', 'M8 13h8M8 17h5'] }
]

const sidebarEl = ref(null)
const toggleBtn = ref(null)

// Esc and backdrop clicks hand focus back to the toggle that opened the overlay;
// the focused element would otherwise vanish with the labels when the sidebar collapses.
// Nav link clicks skip this: the navigation moves focus on its own terms.
const collapseAndRestoreFocus = async () => {
  closeOverlay()
  await nextTick()
  toggleBtn.value?.focus()
}

const onDocumentKeydown = (e) => {
  // A footer dropdown that handled Esc (closing itself) marks the event; don't also collapse.
  if (e.defaultPrevented) return
  if (e.key === 'Escape' && overlayOpen.value) collapseAndRestoreFocus()
}

// Drawer-style focus handling, only while the expanded overlay is open: keep Tab inside it.
const onKeydown = (e) => {
  if (!overlayOpen.value || e.key !== 'Tab') return
  const focusable = sidebarEl.value.querySelectorAll('a[href], button:not([disabled])')
  if (!focusable.length) return
  const first = focusable[0]
  const last = focusable[focusable.length - 1]
  if (e.shiftKey && document.activeElement === first) {
    e.preventDefault()
    last.focus()
  } else if (!e.shiftKey && document.activeElement === last) {
    e.preventDefault()
    first.focus()
  }
}

onMounted(() => document.addEventListener('keydown', onDocumentKeydown))
onBeforeUnmount(() => document.removeEventListener('keydown', onDocumentKeydown))
</script>

<style scoped>
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--surface);
  border-right: 1px solid var(--border);
  z-index: var(--z-sidebar);
  /* No overflow here: the footer dropdowns must be able to escape the sidebar.
     Only the nav list scrolls. */
  min-width: 0;
}

.sidebar-brand {
  height: var(--topbar-height);
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: 0 var(--space-4);
  border-bottom: 1px solid var(--border);
}

.sidebar.is-collapsed .sidebar-brand {
  justify-content: center;
  padding: 0;
}

.brand-mark {
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-sm);
  background: var(--primary);
  color: #fff;
}

.brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
  line-height: var(--leading-tight);
}

.brand-name {
  font-size: var(--text-base);
  font-weight: 700;
  color: var(--text);
  letter-spacing: -0.015em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-subtitle {
  font-size: var(--text-xs);
  color: var(--text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-nav {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: var(--space-4) var(--space-3);
}

.sidebar-nav ul {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.nav-link {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  width: 100%;
  min-height: 36px;
  padding: var(--space-2) var(--space-3);
  border: none;
  background: none;
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  font-family: inherit;
  font-size: var(--text-sm);
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
  transition: background var(--transition-fast), color var(--transition-fast);
}

.nav-link:hover {
  background: var(--surface-muted);
  color: var(--text);
}

.nav-link:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

/* Match on aria-current: router-link-active also matches '/' on every path. */
.nav-link[aria-current='page'] {
  background: var(--primary-soft);
  color: var(--primary);
}

.nav-link[aria-current='page']::before {
  content: '';
  position: absolute;
  left: calc(-1 * var(--space-3));
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
  background: var(--primary);
}

.nav-icon {
  flex-shrink: 0;
}

.nav-icon.flipped {
  transform: rotate(180deg);
}

.nav-label {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar.is-collapsed .nav-link {
  justify-content: center;
  padding: var(--space-2);
}

.sidebar-footer {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-3);
  border-top: 1px solid var(--border);
}

/* Small screens (see the breakpoint note in useSidebar.js): the sidebar stays in the grid
   as the 72px rail. Expanding it floats a 248px panel over the page instead of squeezing
   the content; the grid column keeps its 72px so the content does not move. */
@media (max-width: 899px) {
  .sidebar.is-overlay {
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    width: var(--sidebar-width);
    /* Above the backdrop (--z-overlay) so the panel itself stays clickable. */
    z-index: calc(var(--z-overlay) + 1);
    box-shadow: var(--shadow-lg);
  }
}

.sidebar-backdrop {
  position: fixed;
  inset: 0;
  z-index: var(--z-overlay);
  background: rgba(15, 23, 42, 0.5);
}

@media (prefers-reduced-motion: reduce) {
  .sidebar {
    transition: none !important;
  }
}
</style>
