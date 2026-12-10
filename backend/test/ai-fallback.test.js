import test from 'node:test';
import assert from 'node:assert/strict';
import { calculateFallbackRecommendations } from '../src/services/ai/controller/ai-controller.js';

const item = ({ itemId, currentStock, minStock, dailyQuantity, leadTimeDays = 3 }) => ({
  item_id: itemId,
  name: `Item ${itemId}`,
  current_stock: currentStock,
  min_stock: minStock,
  lead_time_days: leadTimeDays,
  daily_outflow_history: Array(28).fill(dailyQuantity),
});

test('fallback computes weekly demand, restock quantity, and urgency', () => {
  const results = calculateFallbackRecommendations([
    item({ itemId: 1, currentStock: 3, minStock: 5, dailyQuantity: 1 }),
    item({ itemId: 2, currentStock: 8, minStock: 5, dailyQuantity: 1 }),
    item({ itemId: 3, currentStock: 100, minStock: 5, dailyQuantity: 0 }),
  ]);

  assert.deepEqual(
    results.map(({ predicted_demand_7d, recommended_qty, priority }) => ({
      predicted_demand_7d,
      recommended_qty,
      priority,
    })),
    [
      { predicted_demand_7d: 7, recommended_qty: 9, priority: 'tinggi' },
      { predicted_demand_7d: 7, recommended_qty: 4, priority: 'sedang' },
      { predicted_demand_7d: 0, recommended_qty: 0, priority: 'rendah' },
    ],
  );
  assert.equal(results[0].explanation, null);
});
