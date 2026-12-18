import type {
  AuthResponse,
  LoginRequest,
  OrganizationResponse,
  PermissionsResponse,
  RegisterRequest,
  TokenResponse,
  UserResponse,
} from "@/schemas/auth"

const API_BASE =
  import.meta.env.VITE_API_URL || (import.meta.env.DEV ? "http://localhost:8000/api/v1" : "")

const STORAGE_KEYS = {
  tokens: "shomei_tokens",
  orgId: "shomei_active_org_id",
} as const

export function getStoredTokens(): TokenResponse | null {
  try {
    const raw = localStorage.getItem(STORAGE_KEYS.tokens)
    return raw ? (JSON.parse(raw) as TokenResponse) : null
  } catch {
    return null
  }
}

export function setStoredTokens(tokens: TokenResponse | null): void {
  if (!tokens) {
    localStorage.removeItem(STORAGE_KEYS.tokens)
    return
  }
  localStorage.setItem(STORAGE_KEYS.tokens, JSON.stringify(tokens))
}

export function getStoredOrgId(): string | null {
  return localStorage.getItem(STORAGE_KEYS.orgId)
}

export function setStoredOrgId(orgId: string | null): void {
  if (!orgId) {
    localStorage.removeItem(STORAGE_KEYS.orgId)
    return
  }
  localStorage.setItem(STORAGE_KEYS.orgId, orgId)
}

async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
  includeOrgHeader = false,
): Promise<T> {
  if (!API_BASE) {
    throw new Error("API is not configured. Set VITE_API_URL to the deployed API base URL.")
  }

  const tokens = getStoredTokens()
  const headers = new Headers(options.headers)

  if (!headers.has("Content-Type") && options.body) {
    headers.set("Content-Type", "application/json")
  }
  if (tokens?.access_token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${tokens.access_token}`)
  }
  if (includeOrgHeader) {
    const orgId = getStoredOrgId()
    if (orgId && !headers.has("X-Organization-ID")) {
      headers.set("X-Organization-ID", orgId)
    }
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
    credentials: "include",
  })

  if (!response.ok) {
    let detail = `Request failed (${response.status})`
    try {
      const body = await response.json()
      if (typeof body?.detail === "string") {
        detail = body.detail
      } else if (Array.isArray(body?.detail) && body.detail[0]?.msg) {
        detail = body.detail[0].msg
      }
    } catch {
      // ignore non-JSON error bodies
    }
    throw new Error(detail)
  }

  return (await response.json()) as T
}

export async function login(data: LoginRequest): Promise<AuthResponse> {
  const res = await apiRequest<AuthResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(data),
  })
  setStoredTokens(res.tokens)
  return res
}

export async function registerUser(data: RegisterRequest): Promise<AuthResponse> {
  const res = await apiRequest<AuthResponse>("/auth/register", {
    method: "POST",
    body: JSON.stringify(data),
  })
  setStoredTokens(res.tokens)
  return res
}

export async function logoutUser(): Promise<void> {
  const tokens = getStoredTokens()
  try {
    await apiRequest<{ message: string }>("/auth/logout", {
      method: "POST",
      body: JSON.stringify(tokens?.refresh_token ? { refresh_token: tokens.refresh_token } : {}),
    })
  } catch {
    // clear local session even if server is offline
  } finally {
    setStoredTokens(null)
    setStoredOrgId(null)
  }
}

export async function refreshSession(): Promise<TokenResponse> {
  const tokens = getStoredTokens()
  const res = await apiRequest<TokenResponse>("/auth/refresh", {
    method: "POST",
    body: JSON.stringify(tokens?.refresh_token ? { refresh_token: tokens.refresh_token } : {}),
  })
  setStoredTokens(res)
  return res
}

export function getCurrentUser(): Promise<UserResponse> {
  return apiRequest<UserResponse>("/auth/me")
}

export function listOrganizations(): Promise<OrganizationResponse[]> {
  return apiRequest<OrganizationResponse[]>("/organizations/")
}

export function getPermissions(): Promise<PermissionsResponse> {
  return apiRequest<PermissionsResponse>("/auth/permissions", {}, true)
}

export async function computeSha256Hex(file: File | ArrayBuffer | string): Promise<string> {
  let buffer: ArrayBuffer
  if (typeof file === "string") {
    buffer = new TextEncoder().encode(file).buffer as ArrayBuffer
  } else if (file instanceof File) {
    buffer = await file.arrayBuffer()
  } else {
    buffer = file
  }
  const digest = await crypto.subtle.digest("SHA-256", buffer)
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("")
}
