const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api/v1";

export const STORAGE_KEYS = {
  accessToken: "kestrel_access_token",
  refreshToken: "kestrel_refresh_token",
  guestCartToken: "kestrel_guest_cart_token",
};

export class ApiError extends Error {
  status: number;
  code: string;
  details: Record<string, unknown>;

  constructor(message: string, status: number, code = "api_error", details: Record<string, unknown> = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

export function getAccessToken(): string | null {
  return localStorage.getItem(STORAGE_KEYS.accessToken);
}

export function getRefreshToken(): string | null {
  return localStorage.getItem(STORAGE_KEYS.refreshToken);
}

export function setAuthTokens(accessToken: string, refreshToken: string): void {
  localStorage.setItem(STORAGE_KEYS.accessToken, accessToken);
  localStorage.setItem(STORAGE_KEYS.refreshToken, refreshToken);
}

export function clearAuthTokens(): void {
  localStorage.removeItem(STORAGE_KEYS.accessToken);
  localStorage.removeItem(STORAGE_KEYS.refreshToken);
}

export function getGuestCartToken(): string | null {
  return localStorage.getItem(STORAGE_KEYS.guestCartToken);
}

export function setGuestCartToken(token: string): void {
  localStorage.setItem(STORAGE_KEYS.guestCartToken, token);
}

export function clearGuestCartToken(): void {
  localStorage.removeItem(STORAGE_KEYS.guestCartToken);
}

let refreshPromise: Promise<string | null> | null = null;

async function tryRefreshToken(): Promise<string | null> {
  const refresh = getRefreshToken();
  if (!refresh) return null;
  if (!refreshPromise) {
    refreshPromise = fetch(`${API_BASE}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refresh }),
    })
      .then(async (res) => {
        if (!res.ok) {
          clearAuthTokens();
          return null;
        }
        const data = await res.json();
        setAuthTokens(data.access_token, data.refresh_token);
        return data.access_token as string;
      })
      .catch(() => {
        clearAuthTokens();
        return null;
      })
      .finally(() => {
        refreshPromise = null;
      });
  }
  return refreshPromise;
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit & { skipAuthRefresh?: boolean } = {},
): Promise<T> {
  const { skipAuthRefresh, headers: rawHeaders, ...rest } = options;
  const headers = new Headers(rawHeaders);
  if (rest.body && !(rest.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const token = getAccessToken();
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  const guestToken = getGuestCartToken();
  if (guestToken && !headers.has("X-Guest-Cart-Token")) {
    headers.set("X-Guest-Cart-Token", guestToken);
  }

  const res = await fetch(`${API_BASE}${path}`, { ...rest, headers });

  if (res.status === 401 && !skipAuthRefresh && getRefreshToken() && !path.startsWith("/auth/")) {
    const newToken = await tryRefreshToken();
    if (newToken) {
      headers.set("Authorization", `Bearer ${newToken}`);
      const retry = await fetch(`${API_BASE}${path}`, { ...rest, headers });
      return parseResponse<T>(retry);
    }
  }

  return parseResponse<T>(res);
}

async function parseResponse<T>(res: Response): Promise<T> {
  const text = await res.text();
  const data = text ? JSON.parse(text) : null;
  if (!res.ok) {
    const errBody = data?.error;
    throw new ApiError(
      errBody?.message || data?.detail || `Request failed (${res.status})`,
      res.status,
      errBody?.code || "request_failed",
      errBody?.details || {},
    );
  }
  return data as T;
}
