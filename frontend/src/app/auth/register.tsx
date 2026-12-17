import { useState } from "react"
import { Link, useNavigate } from "react-router-dom"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { AlertCircle } from "lucide-react"
import { registerSchema, type RegisterFormValues } from "@/schemas/auth"
import { useAuthStore } from "@/core/authStore"
import { Button } from "@/shared/ui/Button"
import { AuthShell } from "@/app/auth/AuthShell"

export default function RegisterPage() {
  const navigate = useNavigate()
  const signUp = useAuthStore((s) => s.signUp)
  const [error, setError] = useState<string | null>(null)

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
  })

  const onSubmit = async (values: RegisterFormValues) => {
    setError(null)
    try {
      await signUp({
        full_name: values.full_name,
        email: values.email,
        organization_name: values.organization_name || undefined,
        password: values.password,
      })
      navigate("/dashboard")
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registration failed. Please try again.")
    }
  }

  const inputClass =
    "w-full rounded-xl border border-white/10 bg-[#0B111B]/80 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 outline-none transition focus:border-emerald-400/60 focus:ring-2 focus:ring-emerald-500/20"

  return (
    <AuthShell
      title="Create workspace"
      subtitle="Provision your tenant with org_admin RBAC & immutable audit logging"
    >
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-3.5">
        {error && (
          <div className="flex items-start gap-2 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3.5 py-2.5 text-xs text-rose-200">
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="auth-reveal">
          <label htmlFor="full_name" className="mb-1 block text-xs font-medium text-slate-300">
            Full name
          </label>
          <input id="full_name" placeholder="Alice Verma" {...register("full_name")} className={inputClass} />
          {errors.full_name && <p className="mt-1 text-xs text-rose-400">{errors.full_name.message}</p>}
        </div>

        <div className="auth-reveal">
          <label htmlFor="org_name" className="mb-1 block text-xs font-medium text-slate-300">
            Organization name
          </label>
          <input id="org_name" placeholder="Acme Finance Pvt Ltd" {...register("organization_name")} className={inputClass} />
        </div>

        <div className="auth-reveal">
          <label htmlFor="reg_email" className="mb-1 block text-xs font-medium text-slate-300">
            Work email
          </label>
          <input id="reg_email" type="email" placeholder="alice@acme.com" {...register("email")} className={inputClass} />
          {errors.email && <p className="mt-1 text-xs text-rose-400">{errors.email.message}</p>}
        </div>

        <div className="auth-reveal grid gap-3 sm:grid-cols-2">
          <div>
            <label htmlFor="reg_password" className="mb-1 block text-xs font-medium text-slate-300">
              Password
            </label>
            <input id="reg_password" type="password" placeholder="Min 8 chars" {...register("password")} className={inputClass} />
            {errors.password && <p className="mt-1 text-xs text-rose-400">{errors.password.message}</p>}
          </div>
          <div>
            <label htmlFor="confirm_password" className="mb-1 block text-xs font-medium text-slate-300">
              Confirm
            </label>
            <input id="confirm_password" type="password" placeholder="Repeat" {...register("confirm_password")} className={inputClass} />
            {errors.confirm_password && (
              <p className="mt-1 text-xs text-rose-400">{errors.confirm_password.message}</p>
            )}
          </div>
        </div>

        <Button type="submit" size="lg" loading={isSubmitting} className="auth-reveal w-full mt-2">
          Create account
        </Button>

        <p className="auth-reveal pt-2 text-center text-xs text-slate-400">
          Already have an account?{" "}
          <Link to="/login" className="font-medium text-emerald-400 hover:text-emerald-300">
            Sign in
          </Link>
        </p>
      </form>
    </AuthShell>
  )
}
