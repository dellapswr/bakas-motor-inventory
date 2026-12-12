import { request } from './client.js';

export async function listItems() {
  const payload = await request('/items');
  return payload.data;
}

export async function createItem(data) {
  const payload = await request('/items', { method: 'POST', body: data });
  return payload.data;
}

export async function updateItem(id, data) {
  const payload = await request(`/items/${id}`, { method: 'PUT', body: data });
  return payload.data;
}
