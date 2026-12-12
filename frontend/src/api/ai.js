import { request } from './client.js';

export async function createRecommendations(asOfDate) {
  const payload = await request('/ai/recommendations', {
    method: 'POST',
    body: { as_of_date: asOfDate },
  });
  return payload.data;
}

export async function sendChatMessage(message) {
  const payload = await request('/ai/chat', {
    method: 'POST',
    body: { message },
  });
  return payload.data;
}
