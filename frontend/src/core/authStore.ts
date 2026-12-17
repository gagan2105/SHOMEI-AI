import { create } from "zustand"
import type { OrganizationResponse, UserResponse } from "@/schemas/auth"
import {
  getCurrentUser,
  getPermissions,
  getStoredOrgId,
  getStoredTokens,
  listOrganizations,
  login as loginApi,
  logoutUser,
  registerUser,
  setStoredOrgId,
} from "@/core/authService"
import type { LoginRequest, RegisterRequest } from "@/schemas/auth"

interface AuthState {
  user: UserResponse | null
  organizations: OrganizationResponse[]
  activeOrg: OrganizationResponse | null
  roles: string[]
  permissions: string[]
  isPreviewMode: boolean
  isLoading: boolean
  initialized: boolean
  setPreviewMode: (enabled: boolean) => void
  initialize: () => Promise<void>
  signIn: (data: LoginRequest) => Promise<void>
  signUp: (data: RegisterRequest) => Promise<void>
  signOut: () => Promise<void>
  selectOrg: (orgId: string) => Promise<void>
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  organizations: [],
  activeOrg: null,
  roles: [],
  permissions: [],
  isPreviewMode: false,
  isLoading: false,
  initialized: false,

  setPreviewMode: (enabled) => {
    set({
      isPreviewMode: enabled,
      roles: enabled ? ["org_admin"] : get().roles,
    })
  },

  initialize: async () => {
    const tokens = getStoredTokens()
    if (!tokens?.access_token) {
      set({ initialized: true })
      return
    }
    set({ isLoading: true })
    try {
      const [user, orgs] = await Promise.all([getCurrentUser(), listOrganizations()])
      const storedOrgId = getStoredOrgId()
      const activeOrg = orgs.find((o) => o.id === storedOrgId) ?? orgs[0] ?? null
      if (activeOrg) setStoredOrgId(activeOrg.id)

      let roles: string[] = []
      let permissions: string[] = []
      if (activeOrg) {
        const permRes = await getPermissions()
        roles = permRes.roles
        permissions = permRes.permissions
      }

      set({
        user,
        organizations: orgs,
        activeOrg,
        roles,
        permissions,
        isPreviewMode: false,
        initialized: true,
        isLoading: false,
      })
    } catch {
      set({
        user: null,
        organizations: [],
        activeOrg: null,
        roles: [],
        permissions: [],
        initialized: true,
        isLoading: false,
      })
    }
  },

  signIn: async (data) => {
    set({ isLoading: true })
    try {
      const res = await loginApi(data)
      const orgs = await listOrganizations()
      const activeOrg = orgs[0] ?? null
      if (activeOrg) setStoredOrgId(activeOrg.id)
      const permRes = activeOrg ? await getPermissions() : { roles: [], permissions: [] }

      set({
        user: res.user,
        organizations: orgs,
        activeOrg,
        roles: permRes.roles,
        permissions: permRes.permissions,
        isPreviewMode: false,
        isLoading: false,
        initialized: true,
      })
    } catch (err) {
      set({ isLoading: false })
      throw err
    }
  },

  signUp: async (data) => {
    set({ isLoading: true })
    try {
      const res = await registerUser(data)
      const orgs = await listOrganizations()
      const activeOrg = orgs[0] ?? null
      if (activeOrg) setStoredOrgId(activeOrg.id)
      const permRes = activeOrg ? await getPermissions() : { roles: [], permissions: [] }

      set({
        user: res.user,
        organizations: orgs,
        activeOrg,
        roles: permRes.roles,
        permissions: permRes.permissions,
        isPreviewMode: false,
        isLoading: false,
        initialized: true,
      })
    } catch (err) {
      set({ isLoading: false })
      throw err
    }
  },

  signOut: async () => {
    await logoutUser()
    set({
      user: null,
      organizations: [],
      activeOrg: null,
      roles: [],
      permissions: [],
      isPreviewMode: false,
    })
  },

  selectOrg: async (orgId) => {
    const org = get().organizations.find((o) => o.id === orgId) ?? null
    if (!org) return
    setStoredOrgId(org.id)
    const permRes = await getPermissions()
    set({
      activeOrg: org,
      roles: permRes.roles,
      permissions: permRes.permissions,
    })
  },
}))
