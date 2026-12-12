import { request } from './client.js';

export async function login(username, password) {
  const payload = await request('/auth/login', {
    method: 'POST',
    auth: false,
    body: { username, password },
  });
  return payload.data;
}

export function logout(refreshToken) {
  return request('/auth/logout', {
    method: 'POST',
    auth: false,
    body: { refresh_token: refreshToken },
  });
}
