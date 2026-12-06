import React, { createContext, useContext, useEffect, useState } from 'react';
import { PortalType, UserProfile } from '../types';
import { apiFetch } from '../services/api';

interface AuthContextValue {
  user: UserProfile | null;
  token: string | null;
  loading: boolean;
  login: (email: string, password: string, portalType: PortalType) => Promise<UserProfile>;
  registerEmployee: (fullName: string, email: string, password: string, departmentId: number) => Promise<UserProfile>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserProfile | null>(() => {
    const raw = localStorage.getItem('resolveiq_user');
    return raw ? JSON.parse(raw) : null;
  });
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('resolveiq_token'));
  const [loading, setLoading] = useState<boolean>(false);

  useEffect(() => {
    if (token && !user) {
      setLoading(true);
      apiFetch<UserProfile>('/api/v1/auth/me')
        .then((u) => {
          setUser(u);
          localStorage.setItem('resolveiq_user', JSON.stringify(u));
        })
        .catch(() => {
          localStorage.removeItem('resolveiq_token');
          localStorage.removeItem('resolveiq_user');
          setToken(null);
          setUser(null);
        })
        .finally(() => setLoading(false));
    }
  }, [token, user]);

  const login = async (email: string, password: string, portalType: PortalType): Promise<UserProfile> => {
    const res = await apiFetch<{ access_token: string; user: UserProfile }>('/api/v1/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password, portal_type: portalType }),
    });
    localStorage.setItem('resolveiq_token', res.access_token);
    localStorage.setItem('resolveiq_user', JSON.stringify(res.user));
    setToken(res.access_token);
    setUser(res.user);
    return res.user;
  };

  const registerEmployee = async (
    fullName: string,
    email: string,
    password: string,
    departmentId: number
  ): Promise<UserProfile> => {
    const res = await apiFetch<{ access_token: string; user: UserProfile }>('/api/v1/auth/register', {
      method: 'POST',
      body: JSON.stringify({ full_name: fullName, email, password, department_id: departmentId }),
    });
    localStorage.setItem('resolveiq_token', res.access_token);
    localStorage.setItem('resolveiq_user', JSON.stringify(res.user));
    setToken(res.access_token);
    setUser(res.user);
    return res.user;
  };

  const logout = () => {
    localStorage.removeItem('resolveiq_token');
    localStorage.removeItem('resolveiq_user');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, loading, login, registerEmployee, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextValue => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
};
