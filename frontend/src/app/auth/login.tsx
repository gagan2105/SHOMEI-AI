import { useState } from "react"
import { Link, useNavigate } from "react-router-dom"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { Eye, EyeOff, AlertCircle } from "lucide-react"
import { loginSchema, type LoginRequest } from "@/schemas/auth"
import { useAuthStore } from "@/core/authStore"
import { Button } from "@/shared/ui/Button"
import { AuthShell } from "@/app/auth/AuthShell"

export default function LoginPage() {
  const navigate = useNavigate()
  const signIn = useAuthStore((s) => s.signIn)
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginRequest>({
    resolver: zodResolver(loginSchema),
  })

  const onSubmit = async (values: LoginRequest) => {
    setError(null)
    try {
      await signIn(values)
      navigate("/dashboard")
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sign in failed. Please try again.")
    }
  }

  return (
    <AuthShell
      title="Welcome back"
      subtitle="Sign in to your SHOMEI AI investigation workspace"
    >
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        {error && (
          <div className="flex items-start gap-2 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3.5 py-2.5 text-xs text-rose-200">
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="auth-reveal">
          <label htmlFor="email" className="mb-1.5 block text-xs font-medium text-slate-300">
            Work email
          </label>
          <input
            id="email"
            type="email"
            autoComplete="email"
            placeholder="alice@acme-finance.com"
            {...register("email")}
            className="w-full rounded-xl border border-white/10 bg-[#0B111B]/80 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 outline-none transition focus:border-emerald-400/60 focus:ring-2 focus:ring-emerald-500/20"
          />
          {errors.email && (
            <p className="mt-1 text-xs text-rose-400">{errors.email.message}</p>
          )}
        </div>

        <div className="auth-reveal">
          <div className="mb-1.5 flex items-center justify-between">
            <label htmlFor="password" className="block text-xs font-medium text-slate-300">
              Password
            </label>
            <Link to="/forgot-password" className="text-xs text-emerald-400 hover:text-emerald-300">
              Forgot password?
            </Link>
          </div>
          <div className="relative">
            <input
              id="password"
              type={showPassword ? "text" : "password"}
              autoComplete="current-password"
              placeholder="••••••••"
              {...register("password")}
              className="w-full rounded-xl border border-white/10 bg-[#0B111B]/80 px-3.5 py-2.5 pr-10 text-sm text-white placeholder-slate-500 outline-none transition focus:border-emerald-400/60 focus:ring-2 focus:ring-emerald-500/20"
            />
            <button
              type="button"
              onClick={() => setShowPassword((s) => !s)}
              aria-label={showPassword ? "Hide password" : "Show password"}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-200"
            >
              {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
          {errors.password && (
            <p className="mt-1 text-xs text-rose-400">{errors.password.message}</p>
          )}
        </div>

        <Button type="submit" size="lg" loading={isSubmitting} className="auth-reveal w-full mt-2">
          Sign in
        </Button>

        <p className="auth-reveal pt-2 text-center text-xs text-slate-400">
          Don&apos;t have an account?{" "}
          <Link to="/register" className="font-medium text-emerald-400 hover:text-emerald-300">
            Create workspace
          </Link>
        </p>
      </form>
    </AuthShell>
  )
}
