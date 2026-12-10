import { ref, computed, watch } from 'vue'

const STORAGE_KEY = 'inventory-sidebar-collapsed'

// Breakpoint: 900px is where the 248px sidebar starts eating too much of the content
// (below it the main column would drop under ~650px). Keep this query in sync with the
// `@media (max-width: 899px)` rules in App.vue and AppSidebar.vue; CSS cannot read a JS
// constant, so the value is repeated there.
const SMALL_SCREEN_QUERY = '(max-width: 899px)'

// localStorage can throw (private mode, blocked storage); fall back to expanded.
const readCollapsed = () => {
  try {
    return localStorage.getItem(STORAGE_KEY) === 'true'
  } catch {
    return false
  }
}

// Module-level so App.vue and the sidebar share one state.
// `collapsed` is the desktop preference and is the only value persisted.
const collapsed = ref(readCollapsed())
// Small-screen expanded state: never persisted, so every load starts as the rail.
const smallExpanded = ref(false)

const mq = window.matchMedia(SMALL_SCREEN_QUERY)
const isSmallScreen = ref(mq.matches)
mq.addEventListener('change', (e) => {
  isSmallScreen.value = e.matches
  // Crossing the breakpoint resets the overlay so it cannot linger (or keep the body
  // scroll-locked) at desktop width.
  smallExpanded.value = false
})

// Expanded overlay on a small screen: sidebar floats above the content with a backdrop.
const overlayOpen = computed(() => isSmallScreen.value && smallExpanded.value)
// Icon-only rail: desktop uses the saved preference, small screens default to the rail.
const compact = computed(() => (isSmallScreen.value ? !smallExpanded.value : collapsed.value))

watch(collapsed, (value) => {
  try {
    localStorage.setItem(STORAGE_KEY, String(value))
  } catch {
    // Persisting is best effort only.
  }
})

// Body scroll lock only while the overlay is open; restored on close.
watch(overlayOpen, (open) => {
  document.body.style.overflow = open ? 'hidden' : ''
})

export function useSidebar() {
  const toggleSidebar = () => {
    if (isSmallScreen.value) smallExpanded.value = !smallExpanded.value
    else collapsed.value = !collapsed.value
  }
  const closeOverlay = () => {
    smallExpanded.value = false
  }

  return { collapsed, isSmallScreen, overlayOpen, compact, toggleSidebar, closeOverlay }
}
