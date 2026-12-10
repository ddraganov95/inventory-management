<template>
  <div class="app-shell" :class="{ 'is-collapsed': collapsed }">
    <AppSidebar
      @show-profile-details="showProfileDetails = true"
      @show-tasks="showTasks = true"
    />

    <div class="app-main">
      <header class="top-bar">
        <div class="top-bar-title">
          <h1 class="page-title">{{ pageTitle }}</h1>
        </div>
        <FilterBar />
      </header>

      <main class="app-content">
        <router-view />
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import AppSidebar from './components/AppSidebar.vue'
import { useSidebar } from './composables/useSidebar'

export default {
  name: 'App',
  components: {
    FilterBar,
    AppSidebar,
    ProfileDetailsModal,
    TasksModal
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const route = useRoute()
    const { collapsed } = useSidebar()

    // Top bar title follows the route; labels come from the same nav keys as the sidebar.
    const routeTitleKeys = {
      '/': 'nav.overview',
      '/inventory': 'nav.inventory',
      '/orders': 'nav.orders',
      '/spending': 'nav.finance',
      '/demand': 'nav.demandForecast',
      '/restocking': 'nav.restocking',
      '/reports': 'nav.reports'
    }
    const pageTitle = computed(() => {
      const key = routeTitleKeys[route.path]
      return key ? t(key) : t('nav.companyName')
    })

    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(loadTasks)

    return {
      t,
      collapsed,
      pageTitle,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>


<style>
/* Design tokens: copied from .claude/skills/saas-redesign/references/tokens.md.
   --font-sans omits Inter on purpose: it was never loaded, so the system stack is what renders. */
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
  --font-sans: ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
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

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: var(--font-sans);
  background: var(--bg);
  color: var(--text-body);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* Shell: sidebar | (top bar / content) */
.app-shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr);
  min-height: 100vh;
  transition: grid-template-columns var(--transition-base);
}

.app-shell.is-collapsed {
  grid-template-columns: var(--sidebar-width-collapsed) minmax(0, 1fr);
}

/* min-width: 0 lets wide children (tables) scroll inside their own container
   instead of stretching the grid column and the page. */
/* grid-column: 2 because the expanded sidebar on small screens is position: fixed, which
   takes it out of the grid flow and would otherwise let this slide into column 1. */
.app-main {
  grid-column: 2;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.top-bar {
  position: sticky;
  top: 0;
  z-index: var(--z-topbar);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2) var(--space-6);
  min-height: var(--topbar-height);
  padding: var(--space-2) var(--content-gutter);
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}

.top-bar-title {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-width: 0;
}

.page-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text);
  letter-spacing: -0.015em;
  white-space: nowrap;
}

.app-content {
  flex: 1;
  width: 100%;
  max-width: var(--content-max-width);
  margin-inline: auto;
  padding: var(--space-6) var(--content-gutter);
}

/* Below 900px the sidebar stays in the grid as the 72px rail (see useSidebar.js for the
   breakpoint). Expanding it overlays the content, so the column never grows past 72px. */
@media (max-width: 899px) {
  :root {
    --content-gutter: var(--space-4);
  }

  .app-shell,
  .app-shell.is-collapsed {
    grid-template-columns: var(--sidebar-width-collapsed) minmax(0, 1fr);
  }

  .top-bar {
    gap: var(--space-2);
  }

  .top-bar > :last-child {
    flex-basis: 100%;
  }
}

/* The four filters wrap to roughly 165px of height on small screens; keeping that sticky
   would cover a quarter of a phone screen, so the bar scrolls with the page below 600px.
   The height query covers phones in landscape, which are wider than 600px but short. */
@media (max-width: 599px), (max-width: 899px) and (max-height: 500px) {
  .top-bar {
    position: static;
  }
}

@media (prefers-reduced-motion: reduce) {
  .app-shell {
    transition: none;
  }
}

.page-header {
  margin-bottom: var(--space-6);
}

.page-header h2 {
  font-size: var(--text-2xl);
  font-weight: 700;
  color: var(--text);
  margin-bottom: var(--space-2);
  letter-spacing: -0.025em;
}

.page-header p {
  color: var(--text-muted);
  font-size: var(--text-base);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr));
  gap: var(--space-5);
  margin-bottom: var(--space-6);
}

.stat-card {
  background: var(--surface);
  padding: var(--space-5);
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
  transition: border-color var(--transition-base), box-shadow var(--transition-base);
}

.stat-card:hover {
  border-color: var(--border-strong);
  box-shadow: var(--shadow-md);
}

.stat-label {
  color: var(--text-muted);
  font-size: var(--text-sm);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: var(--space-2);
}

.stat-value {
  font-size: 2.25rem;
  font-weight: 700;
  color: var(--text);
  letter-spacing: -0.025em;
}

.stat-card.warning .stat-value {
  color: var(--warning);
}

.stat-card.success .stat-value {
  color: var(--success);
}

.stat-card.danger .stat-value {
  color: var(--danger);
}

.stat-card.info .stat-value {
  color: var(--info);
}

.card {
  background: var(--surface);
  border-radius: var(--radius-md);
  padding: var(--space-5);
  border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
  margin-bottom: var(--space-5);
}

.card-header {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2) var(--space-4);
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-4);
  padding-bottom: var(--space-3);
  border-bottom: 1px solid var(--border);
}

.card-title {
  font-size: var(--text-lg);
  font-weight: 700;
  color: var(--text);
  letter-spacing: -0.025em;
}

.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: var(--surface-muted);
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}

th {
  text-align: left;
  padding: var(--space-2) var(--space-3);
  font-weight: 600;
  color: var(--text-muted);
  font-size: var(--text-xs);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

td {
  padding: var(--space-2) var(--space-3);
  border-top: 1px solid var(--surface-muted);
  color: var(--text-body);
  font-size: var(--text-sm);
}

tbody tr {
  transition: background-color var(--transition-fast);
}

tbody tr:hover {
  background: var(--surface-muted);
}

.badge {
  display: inline-block;
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.badge.success,
.badge.increasing {
  background: var(--success-soft);
  color: var(--success-text);
}

.badge.warning,
.badge.medium {
  background: var(--warning-soft);
  color: var(--warning-text);
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: var(--danger-soft);
  color: var(--danger-text);
}

.badge.info,
.badge.low {
  background: var(--info-soft);
  color: var(--info-text);
}

.badge.stable {
  background: var(--surface-sunken);
  color: var(--text-body);
}

.loading {
  text-align: center;
  padding: var(--space-10);
  color: var(--text-muted);
  font-size: var(--text-base);
}

.error {
  background: var(--danger-soft);
  border: 1px solid var(--danger-soft);
  color: var(--danger-text);
  padding: var(--space-4);
  border-radius: var(--radius-sm);
  margin: var(--space-4) 0;
  font-size: var(--text-base);
}
</style>
