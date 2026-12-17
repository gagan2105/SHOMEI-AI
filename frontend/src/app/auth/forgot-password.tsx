import { useState } from "react"
import { Link } from "react-router-dom"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { CheckCircle2 } from "lucide-react"
import { forgotPasswordSchema, type ForgotPasswordRequest } from "@/schemas/auth"
import { Button } from "@/shared/ui/Button"
import { AuthShell } from "@/app/auth/AuthShell"

export default function ForgotPasswordPage() {
  const [submitted, setSubmitted] = useState(false)
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ForgotPasswordRequest>({
    resolver: zodResolver(forgotPasswordSchema),
  })

  const onSubmit = () => {
    setSubmitted(true)
  }

  return (
    <AuthShell
      title="Reset password"
      subtitle="Email delivery is planned for a later stage; authenticated users can change passwords via /auth/change-password."
    >
      {submitted ? (
        <div className="space-y-4">
          <div className="flex items-start gap-3 rounded-xl border border-emerald-400/30 bg-emerald-500/10 p-4 text-sm text-emerald-200">
            <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0" />
            <span>
              Request noted. Configure SMTP and a password-reset backend endpoint to deliver real reset links.
            </span>
          </div>
          <Link to="/login" className="block">
            <Button variant="secondary" className="w-full">Back to sign in</Button>
          </Link>
        </div>
      ) : (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label htmlFor="reset_email" className="mb-1.5 block text-xs font-medium text-slate-300">
              Work email
            </label>
            <input
              id="reset_email"
              type="email"
              placeholder="alice@acme.com"
              {...register("email")}
              className="w-full rounded-xl border border-white/10 bg-[#0B111B]/80 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 outline-none transition focus:border-emerald-400/60 focus:ring-2 focus:ring-emerald-500/20"
            />
            {errors.email && <p className="mt-1 text-xs text-rose-400">{errors.email.message}</p>}
          </div>

          <Button type="submit" size="lg" className="w-full">
            Request reset instructions
          </Button>

          <p className="pt-2 text-center text-xs text-slate-400">
            Remember your password?{" "}
            <Link to="/login" className="font-medium text-emerald-400 hover:text-emerald-300">
              Sign in
            </Link>
          </p>
        </form>
      )}
    </AuthShell>
  )
}
