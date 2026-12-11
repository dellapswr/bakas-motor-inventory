import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import * as authApi from '../api/auth.js';
import { setSessionExpiredHandler } from '../api/client.js';
import { clearSession, getSession, saveSession } from '../api/session.js';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => getSession()?.user ?? null);
  const [sessionExpired, setSessionExpired] = useState(false);

  useEffect(() => {
    setSessionExpiredHandler(() => {
      setUser(null);
      setSessionExpired(true);
    });
  }, []);

  const login = useCallback(async (username, password) => {
    const data = await authApi.login(username, password);
    saveSession({ token: data.token, refreshToken: data.refresh_token, user: data.user });
    setSessionExpired(false);
    setUser(data.user);
  }, []);

  const logout = useCallback(async () => {
    const session = getSession();
    clearSession();
    setSessionExpired(false);
    setUser(null);
    if (session?.refreshToken) {
      try {
        await authApi.logout(session.refreshToken);
      } catch {
        // Sesi lokal sudah dihapus; kegagalan pencabutan token tidak perlu ditampilkan.
      }
    }
  }, []);

  const value = useMemo(
    () => ({ user, sessionExpired, login, logout }),
    [user, sessionExpired, login, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth harus dipakai di dalam AuthProvider');
  return context;
}
