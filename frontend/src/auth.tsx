import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { api } from "./api";

export type User = { id: number; username: string; email: string; role: "admin" | "customer" };

type Auth = {
  user: User | null;
  loading: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
};

const AuthContext = createContext<Auth | null>(null);

// The access token stays in memory; sessionStorage keeps the refresh token until the tab closes.
let access = "";
api.interceptors.request.use((config) => {
  if (access) config.headers.Authorization = `Bearer ${access}`;
  return config;
});

async function loadUser() {
  return (await api.get<User>("/auth/me/")).data;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(() => sessionStorage.getItem("refresh") !== null);

  useEffect(() => {
    const refresh = sessionStorage.getItem("refresh");
    if (!refresh) return;
    api
      .post<{ access: string }>("/auth/refresh/", { refresh })
      .then(async (response) => {
        access = response.data.access;
        setUser(await loadUser());
      })
      .catch(() => sessionStorage.removeItem("refresh"))
      .finally(() => setLoading(false));
  }, []);

  async function login(username: string, password: string) {
    const { data } = await api.post<{ access: string; refresh: string }>("/auth/login/", { username, password });
    access = data.access;
    sessionStorage.setItem("refresh", data.refresh);
    setUser(await loadUser());
  }

  async function logout() {
    const refresh = sessionStorage.getItem("refresh");
    sessionStorage.removeItem("refresh");
    access = "";
    setUser(null);
    if (refresh) await api.post("/auth/logout/", { refresh }).catch(() => {});
  }

  return <AuthContext value={{ user, loading, login, logout }}>{children}</AuthContext>;
}

export function useAuth() {
  const auth = useContext(AuthContext);
  if (!auth) throw new Error("useAuth needs AuthProvider");
  return auth;
}
