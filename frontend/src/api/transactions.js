import { request } from './client.js';

export async function createTransaction({ type, transactionDate, items }) {
  const payload = await request('/transactions', {
    method: 'POST',
    body: {
      type,
      transaction_date: transactionDate,
      items: items.map((item) => ({
        item_id: item.itemId,
        quantity: item.quantity,
        ...(type === 'IN' ? { total_cost: item.totalCost } : {}),
      })),
    },
  });
  return payload.data;
}
