<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div class="card budget-card">
      <div class="budget-control">
        <label for="restock-budget" class="budget-label">{{ t('restocking.budget') }}</label>
        <input
          id="restock-budget"
          v-model.number="budget"
          type="range"
          min="0"
          max="100000"
          step="1000"
          class="budget-slider"
        />
        <span class="budget-value">{{ money(budget, 0) }}</span>
      </div>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('restocking.recommended') }} ({{ lines.length }})</h3>
        </div>
        <div v-if="lines.length === 0" class="empty-state">{{ t('restocking.empty') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th class="col-include">{{ t('restocking.include') }}</th>
                <th>{{ t('restocking.sku') }}</th>
                <th>{{ t('restocking.item') }}</th>
                <th>{{ t('restocking.trend') }}</th>
                <th>{{ t('restocking.shortfall') }}</th>
                <th>{{ t('restocking.unitCost') }}</th>
                <th>{{ t('restocking.quantity') }}</th>
                <th>{{ t('restocking.lineCost') }}</th>
                <th>{{ t('restocking.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="line in lines" :key="line.sku">
                <td class="col-include">
                  <input
                    type="checkbox"
                    v-model="selection[line.sku].included"
                    :aria-label="t('restocking.include')"
                  />
                </td>
                <td><strong>{{ line.sku }}</strong></td>
                <td>{{ translateProductName(line.name) }}</td>
                <td>
                  <span :class="['badge', line.trend]">{{ t(`trends.${line.trend}`) }}</span>
                </td>
                <td>{{ line.shortfall }}</td>
                <td>{{ money(line.unit_cost, 2) }}</td>
                <td>
                  <input
                    type="number"
                    class="qty-input"
                    min="1"
                    :max="line.shortfall"
                    step="1"
                    :value="selection[line.sku].quantity"
                    @change="onQuantityChange(line, $event)"
                  />
                </td>
                <td><strong>{{ money(lineCost(line), 2) }}</strong></td>
                <td>{{ t('restocking.days', { count: line.lead_time_days }) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="card summary-card">
        <div class="summary-grid">
          <div class="summary-item">
            <div class="summary-label">{{ t('restocking.selectedTotal') }}</div>
            <div class="summary-value">{{ money(selectedTotal, 2) }}</div>
          </div>
          <div class="summary-item">
            <div class="summary-label">{{ t('restocking.remaining') }}</div>
            <div :class="['summary-value', { negative: overBudget }]">{{ money(remaining, 2) }}</div>
          </div>
          <div class="summary-item">
            <div class="summary-label">{{ t('restocking.longestLeadTime') }}</div>
            <div class="summary-value">
              {{ longestLeadTime === null ? '-' : t('restocking.days', { count: longestLeadTime }) }}
            </div>
          </div>
        </div>

        <div class="summary-actions">
          <button
            type="button"
            class="place-order-btn"
            :disabled="!canPlaceOrder"
            @click="placeOrder"
          >
            {{ placing ? t('restocking.placing') : t('restocking.placeOrder') }}
          </button>
          <span v-if="overBudget" class="hint hint-danger">{{ t('restocking.overBudget') }}</span>
          <span v-else-if="selectedLines.length === 0" class="hint">{{ t('restocking.nothingSelected') }}</span>
        </div>

        <div v-if="placeError" class="error place-message">{{ placeError }}</div>
        <div v-if="placedOrder" class="success place-message">
          {{ t('restocking.orderPlaced', { orderNumber: placedOrder.order_number }) }}
          <router-link to="/orders" class="view-orders-link">{{ t('restocking.viewOrders') }}</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'

const DEBOUNCE_MS = 300

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, translateProductName } = useI18n()

    const budget = ref(50000)
    const loading = ref(true)
    const error = ref(null)
    const lines = ref([])
    const selection = ref({})
    const placing = ref(false)
    const placeError = ref(null)
    const placedOrder = ref(null)

    let debounceTimer = null
    let requestId = 0

    const money = (amount, decimals) => {
      const rounded = Math.round((Number(amount) || 0) * 100) / 100
      return formatCurrencyWithDecimals(rounded, currentCurrency.value, decimals)
    }

    const loadRecommendations = async () => {
      const requestedBudget = budget.value
      const thisRequest = ++requestId
      try {
        loading.value = true
        error.value = null
        const result = await api.getRestockRecommendations(requestedBudget)

        // Ignore superseded responses
        if (thisRequest !== requestId || requestedBudget !== budget.value) return

        lines.value = result.lines || []
        const next = {}
        for (const line of lines.value) {
          next[line.sku] = { included: true, quantity: line.quantity }
        }
        selection.value = next
        placedOrder.value = null
        placeError.value = null
      } catch (err) {
        if (thisRequest !== requestId) return
        error.value = err.response?.data?.detail || t('restocking.loadError')
        lines.value = []
        selection.value = {}
      } finally {
        if (thisRequest === requestId) {
          loading.value = false
        }
      }
    }

    watch(budget, () => {
      clearTimeout(debounceTimer)
      debounceTimer = setTimeout(loadRecommendations, DEBOUNCE_MS)
    })

    const onQuantityChange = (line, event) => {
      let value = parseInt(event.target.value, 10)
      if (isNaN(value)) value = line.quantity
      value = Math.min(Math.max(value, 1), line.shortfall)
      selection.value[line.sku].quantity = value
      event.target.value = value
    }

    const lineCost = (line) => {
      const entry = selection.value[line.sku]
      const quantity = entry ? entry.quantity : 0
      return Math.round(quantity * line.unit_cost * 100) / 100
    }

    const selectedLines = computed(() =>
      lines.value.filter(line => selection.value[line.sku]?.included)
    )

    const selectedTotal = computed(() => {
      const total = selectedLines.value.reduce((sum, line) => sum + lineCost(line), 0)
      return Math.round(total * 100) / 100
    })

    const remaining = computed(() => Math.round((budget.value - selectedTotal.value) * 100) / 100)

    const overBudget = computed(() => remaining.value < 0)

    const longestLeadTime = computed(() => {
      if (selectedLines.value.length === 0) return null
      return Math.max(...selectedLines.value.map(line => line.lead_time_days))
    })

    const canPlaceOrder = computed(() =>
      selectedLines.value.length > 0 && !overBudget.value && !placing.value
    )

    const placeOrder = async () => {
      if (!canPlaceOrder.value) return
      placing.value = true
      placeError.value = null
      placedOrder.value = null
      try {
        const order = await api.createRestockOrder({
          budget: budget.value,
          items: selectedLines.value.map(line => ({
            sku: line.sku,
            quantity: selection.value[line.sku].quantity
          }))
        })
        placedOrder.value = order
      } catch (err) {
        placeError.value = err.response?.data?.detail || t('restocking.placeError')
      } finally {
        placing.value = false
      }
    }

    onMounted(loadRecommendations)

    onBeforeUnmount(() => {
      clearTimeout(debounceTimer)
      requestId++
    })

    return {
      t,
      budget,
      loading,
      error,
      lines,
      selection,
      placing,
      placeError,
      placedOrder,
      money,
      translateProductName,
      onQuantityChange,
      lineCost,
      selectedLines,
      selectedTotal,
      remaining,
      overBudget,
      longestLeadTime,
      canPlaceOrder,
      placeOrder
    }
  }
}
</script>

<style scoped>
.budget-card {
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.5rem;
}

.budget-control {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.budget-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #64748b;
  white-space: nowrap;
}

.budget-slider {
  flex: 1;
  accent-color: #3b82f6;
}

.budget-value {
  min-width: 110px;
  text-align: right;
  font-size: 1.25rem;
  font-weight: 700;
  color: #0f172a;
}

.col-include {
  width: 80px;
  text-align: center;
}

.qty-input {
  width: 80px;
  padding: 0.375rem 0.5rem;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 0.875rem;
  color: #0f172a;
}

.qty-input:focus {
  outline: none;
  border-color: #3b82f6;
}

.empty-state {
  padding: 2rem;
  text-align: center;
  color: #64748b;
}

.summary-card {
  padding: 1.5rem;
  margin-top: 1.5rem;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
  margin-bottom: 1.5rem;
}

.summary-label {
  font-size: 0.813rem;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.summary-value {
  margin-top: 0.25rem;
  font-size: 1.5rem;
  font-weight: 700;
  color: #0f172a;
}

.summary-value.negative {
  color: #dc2626;
}

.summary-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.place-order-btn {
  padding: 0.625rem 1.25rem;
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.place-order-btn:hover:not(:disabled) {
  background: #2563eb;
}

.place-order-btn:disabled {
  background: #cbd5e1;
  cursor: not-allowed;
}

.hint {
  font-size: 0.875rem;
  color: #64748b;
}

.hint-danger {
  color: #dc2626;
  font-weight: 600;
}

.place-message {
  margin-top: 1rem;
}

.success {
  padding: 0.75rem 1rem;
  background: #d1fae5;
  color: #065f46;
  border-radius: 6px;
  font-size: 0.875rem;
}

.view-orders-link {
  margin-left: 0.5rem;
  color: #2563eb;
  font-weight: 600;
}

/* Let the label, slider and value wrap instead of widening the page on phones. */
@media (max-width: 899px) {
  .budget-control {
    flex-wrap: wrap;
  }
}
</style>
