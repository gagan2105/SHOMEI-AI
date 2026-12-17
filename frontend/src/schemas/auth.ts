import { z } from "zod"

export const loginSchema = z.object({
  email: z.string().trim().email("Please enter a valid email address"),
  password: z.string().min(8, "Password must be at least 8 characters").max(72),
})

export const registerSchema = z
  .object({
    full_name: z.string().trim().min(2, "Full name must be at least 2 characters").max(255),
    email: z.string().trim().email("Please enter a valid email address"),
    organization_name: z.string().trim().max(255).optional(),
    password: z.string().min(8, "Password must be at least 8 characters").max(72),
    confirm_password: z.string().min(8, "Please confirm your password").max(72),
  })
  .refine((data) => data.password === data.confirm_password, {
    message: "Passwords do not match",
    path: ["confirm_password"],
  })

export const forgotPasswordSchema = z.object({
  email: z.string().trim().email("Please enter a valid email address"),
})

export type LoginRequest = z.infer<typeof loginSchema>
export type RegisterFormValues = z.infer<typeof registerSchema>
export type RegisterRequest = Omit<RegisterFormValues, "confirm_password">
export type ForgotPasswordRequest = z.infer<typeof forgotPasswordSchema>

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}

export interface UserResponse {
  id: string
  email: string
  full_name: string
  is_active: boolean
  is_verified: boolean
  avatar_url?: string | null
  created_at: string
  updated_at: string
  last_login?: string | null
}

export interface AuthResponse {
  user: UserResponse
  tokens: TokenResponse
}

export interface OrganizationResponse {
  id: string
  name: string
  slug: string
  display_name?: string | null
  currency: string
  timezone: string
  is_active: boolean
  owner_id: string
}

export interface PermissionsResponse {
  user_id: string
  organization_id: string
  roles: string[]
  permissions: string[]
}
