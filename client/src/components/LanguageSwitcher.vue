<template>
  <div
    ref="rootEl"
    class="language-switcher"
    :class="{ compact }"
    @focusout="onFocusOut"
    @keydown.esc="onEscape"
  >
    <button
      ref="triggerEl"
      class="language-button"
      :aria-label="compact ? localeName : undefined"
      :title="compact ? localeName : undefined"
      aria-haspopup="true"
      :aria-expanded="String(isDropdownOpen)"
      @click="toggleDropdown"
    >
      <svg
        width="20"
        height="20"
        viewBox="0 0 20 20"
        fill="none"
        class="globe-icon"
      >
        <circle cx="10" cy="10" r="7.5" stroke="currentColor" stroke-width="1.5"/>
        <path d="M3 10H17" stroke="currentColor" stroke-width="1.5"/>
        <path d="M10 3C10 3 7.5 5.5 7.5 10C7.5 14.5 10 17 10 17" stroke="currentColor" stroke-width="1.5"/>
        <path d="M10 3C10 3 12.5 5.5 12.5 10C12.5 14.5 10 17 10 17" stroke="currentColor" stroke-width="1.5"/>
      </svg>
      <span v-if="!compact" class="language-label">{{ localeName }}</span>
      <svg
        v-if="!compact"
        class="chevron"
        :class="{ 'chevron-open': isDropdownOpen }"
        width="16"
        height="16"
        viewBox="0 0 16 16"
        fill="none"
      >
        <path d="M4 6L8 10L12 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      </svg>
    </button>

    <div v-if="isDropdownOpen" class="dropdown-menu" @mousedown.prevent>
      <button
        v-for="locale in availableLocales"
        :key="locale"
        class="dropdown-item"
        :class="{ active: currentLocale === locale }"
        @click="selectLanguage(locale)"
      >
        <span class="language-name">{{ getLanguageName(locale) }}</span>
        <svg
          v-if="currentLocale === locale"
          width="18"
          height="18"
          viewBox="0 0 18 18"
          fill="none"
          class="check-icon"
        >
          <path d="M4 9L7.5 12.5L14 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useI18n } from '../composables/useI18n'

defineProps({
  // Icon-only rendering for the collapsed sidebar rail
  compact: { type: Boolean, default: false }
})

const { currentLocale, setLocale, availableLocales, localeName } = useI18n()

const isDropdownOpen = ref(false)
const rootEl = ref(null)
const triggerEl = ref(null)

const languageNames = {
  en: 'English',
  ja: '日本語'
}

const getLanguageName = (locale) => {
  return languageNames[locale] || locale
}

const toggleDropdown = () => {
  isDropdownOpen.value = !isDropdownOpen.value
}

// Close only when focus leaves the whole component. Moving focus between the
// trigger and an item inside the menu must keep it open (replaces a blur + timeout).
const onFocusOut = (e) => {
  if (!rootEl.value?.contains(e.relatedTarget)) isDropdownOpen.value = false
}

// Esc closes just the menu and returns focus to the trigger. stopPropagation and
// preventDefault keep the sidebar overlay's document-level Esc handler from also firing.
const onEscape = (e) => {
  if (!isDropdownOpen.value) return
  e.stopPropagation()
  e.preventDefault()
  isDropdownOpen.value = false
  triggerEl.value?.focus()
}

const selectLanguage = (locale) => {
  setLocale(locale)
  // Items unmount on close, which would drop focus to <body>; give it back to the trigger.
  isDropdownOpen.value = false
  triggerEl.value?.focus()
}
</script>

<style scoped>
.language-switcher {
  position: relative;
}

.language-button {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  width: 100%;
  min-height: 36px;
  padding: var(--space-2) var(--space-3);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: background var(--transition-fast), border-color var(--transition-fast);
  font-family: inherit;
  font-size: var(--text-sm);
  color: var(--text-body);
}

.language-button:hover {
  background: var(--surface-muted);
  border-color: var(--border-strong);
}

.language-button:focus-visible,
.dropdown-item:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

.compact .language-button {
  justify-content: center;
  padding: var(--space-2);
}

.globe-icon {
  color: var(--text-muted);
  flex-shrink: 0;
}

.language-label {
  font-weight: 500;
  flex: 1;
  text-align: left;
}

.chevron {
  color: var(--text-muted);
  transition: transform var(--transition-base);
  flex-shrink: 0;
}

/* The switcher now lives at the bottom of the sidebar, so the chevron points up
   when closed and the menu opens upward. */
.chevron {
  transform: rotate(180deg);
}

.chevron-open {
  transform: rotate(0deg);
}

.dropdown-menu {
  position: absolute;
  bottom: calc(100% + var(--space-2));
  left: 0;
  right: 0;
  min-width: 160px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-lg);
  z-index: var(--z-dropdown);
  overflow: hidden;
}

/* In the 72px rail there is no room above/inside, so open to the right of the rail. */
.compact .dropdown-menu {
  bottom: 0;
  left: calc(100% + var(--space-3));
  right: auto;
  /* Menu starts right of the 72px rail; cap it to the space left on very narrow
     screens so it cannot add horizontal page scroll. */
  max-width: calc(100vw - 72px - var(--space-3) - var(--space-3));
  min-width: min(160px, calc(100vw - 72px - var(--space-3) - var(--space-3)));
}

.dropdown-item {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  background: none;
  border: none;
  text-align: left;
  cursor: pointer;
  transition: background var(--transition-fast);
  font-family: inherit;
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-body);
}

.dropdown-item:hover {
  background: var(--surface-muted);
}

.dropdown-item.active {
  background: var(--primary-soft);
  color: var(--primary);
}

.language-name {
  flex: 1;
}

.check-icon {
  color: var(--primary);
  flex-shrink: 0;
}
</style>
