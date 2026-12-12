import { clearSession, getSession, saveSession } from './session.js';

const BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:3000').replace(/\/$/, '');
const API_URL = `${BASE_URL}/api/v1`;

export class ApiError extends Error {
  constructor(message, status = 0) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

let sessionExpiredHandler = () => {};
let refreshPromise = null;

export function setSessionExpiredHandler(handler) {
  sessionExpiredHandler = handler;
}

async function send(path, { method = 'GET', body, token } = {}) {
  const headers = {};
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  if (token) headers.Authorization = `Bearer ${token}`;

  let response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError('Tidak dapat terhubung ke server. Periksa koneksi Anda lalu coba lagi.');
  }

  let payload = null;
  try {
    payload = await response.json();
  } catch {
    payload = null;
  }

  if (!response.ok) {
    throw new ApiError(payload?.message || 'Terjadi kesalahan pada server.', response.status);
  }
  return payload;
}

// Rotasi refresh token hanya boleh berjalan satu kali pada satu waktu,
// karena refresh token bersifat sekali pakai.
function refreshSession() {
  if (refreshPromise) return refreshPromise;

  refreshPromise = (async () => {
    const session = getSession();
    if (!session) throw new ApiError('Sesi tidak ditemukan.', 401);
    const payload = await send('/auth/refresh', {
      method: 'POST',
      body: { refresh_token: session.refreshToken },
    });
    const { token, refresh_token: refreshToken, user } = payload.data;
    // Respons refresh tidak memuat nama, jadi data pengguna lama dipertahankan.
    const next = { token, refreshToken, user: { ...session.user, ...user } };
    saveSession(next);
    return next;
  })().finally(() => {
    refreshPromise = null;
  });

  return refreshPromise;
}

export async function request(path, options = {}) {
  const { auth = true, ...rest } = options;
  if (!auth) return send(path, rest);

  const session = getSession();
  if (!session) {
    sessionExpiredHandler();
    throw new ApiError('Sesi berakhir. Silakan masuk kembali.', 401);
  }

  try {
    return await send(path, { ...rest, token: session.token });
  } catch (error) {
    if (!(error instanceof ApiError) || error.status !== 401) throw error;
  }

  try {
    const refreshed = await refreshSession();
    return await send(path, { ...rest, token: refreshed.token });
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) {
      clearSession();
      sessionExpiredHandler();
    }
    throw error;
  }
}
