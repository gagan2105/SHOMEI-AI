import { type ReactNode, useRef } from "react"
import { Link, useNavigate } from "react-router-dom"
import { ArrowRight, ShieldCheck } from "lucide-react"
import { EvidenceCoreScene } from "@/shared/three/EvidenceCoreScene"
import { Logo } from "@/shared/ui/Logo"
import { Badge } from "@/shared/ui/Badge"
import { useAuthStore } from "@/core/authStore"
import { gsap, SHOMEI_EASE, useGSAP } from "@/shared/motion/gsapConfig"
import { useReducedMotion } from "@/shared/motion/useReducedMotion"

export function AuthShell({
  title,
  subtitle,
  children,
}: {
  title: string
  subtitle: string
  children: ReactNode
}) {
  const ref = useRef<HTMLDivElement>(null)
  const navigate = useNavigate()
  const setPreviewMode = useAuthStore((s) => s.setPreviewMode)
  const reduced = useReducedMotion()

  useGSAP(
    () => {
      if (reduced) return
      gsap.from(".auth-reveal", {
        y: 24,
        opacity: 0,
        duration: 0.72,
        stagger: 0.08,
        ease: SHOMEI_EASE.cinematic,
        clearProps: "transform",
      })
    },
    { scope: ref, dependencies: [reduced] },
  )

  return (
    <div ref={ref} className="grid min-h-screen lg:grid-cols-2 aurora-bg">
      {/* Left 3D showcase panel */}
      <div className="relative hidden overflow-hidden border-r border-white/[0.07] lg:flex lg:flex-col lg:justify-between p-10">
        <div className="absolute inset-0">
          <EvidenceCoreScene align="center" intensity={1.05} />
          <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-[#090E16]/90 via-transparent to-[#090E16]/60" />
        </div>

        <div className="relative z-10 flex items-center justify-between">
          <Link to="/">
            <Logo />
          </Link>
          <Badge tone="emerald" pulse>Stage 1 Auth Live</Badge>
        </div>

        <div className="relative z-10 max-w-md">
          <h2 className="font-display text-3xl font-bold leading-tight text-white">
            Immutable provenance for every financial decision.
          </h2>
          <p className="mt-3 text-sm leading-relaxed text-slate-300">
            Cryptographic SHA-256 integrity proofs, database-backed RBAC tenant isolation,
            and human-gated LangGraph investigations in one dark command surface.
          </p>
          <div className="mt-5 flex items-center gap-2 text-xs text-emerald-300">
            <ShieldCheck className="h-4 w-4" />
            <span>Hash verification proves file integrity, never truthfulness.</span>
          </div>
        </div>
      </div>

      {/* Right glass form panel */}
      <div className="relative flex flex-col items-center justify-center px-6 py-12">
        <div className="mb-8 lg:hidden">
          <Link to="/">
            <Logo />
          </Link>
        </div>

        <div className="glass-panel auth-reveal w-full max-w-md rounded-2xl p-8">
          <div className="auth-reveal">
            <h1 className="font-display text-2xl font-bold text-white">{title}</h1>
            <p className="mt-1.5 text-sm text-slate-400">{subtitle}</p>
          </div>

          <div className="mt-7">{children}</div>

          <div className="auth-reveal mt-6 border-t border-white/[0.08] pt-5 flex items-center justify-between text-xs text-slate-400">
            <span>Backend offline?</span>
            <button
              type="button"
              onClick={() => {
                setPreviewMode(true)
                navigate("/dashboard")
              }}
              className="inline-flex items-center gap-1 font-medium text-emerald-400 transition hover:text-emerald-300"
            >
              Preview 3D Dashboard
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
