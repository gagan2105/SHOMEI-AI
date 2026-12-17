import { useRef } from "react"
import { Link, useNavigate } from "react-router-dom"
import {
  ArrowRight,
  Blocks,
  Bot,
  Cpu,
  FileSearch,
  Lock,
  Scale,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  UserCheck,
} from "lucide-react"
import { EvidenceCoreScene } from "@/shared/three/EvidenceCoreScene"
import { GlassCard } from "@/shared/ui/GlassCard"
import { Button } from "@/shared/ui/Button"
import { Badge } from "@/shared/ui/Badge"
import { Logo } from "@/shared/ui/Logo"
import { useAuthStore } from "@/core/authStore"
import { gsap, SHOMEI_EASE, useGSAP } from "@/shared/motion/gsapConfig"
import { useReducedMotion } from "@/shared/motion/useReducedMotion"

const PIPELINE_STEPS = [
  { label: "SHA-256 Hash", desc: "Immutable ingest", tone: "emerald" as const },
  { label: "OCR + SLM", desc: "Field extraction", tone: "violet" as const },
  { label: "Validation", desc: "Decimal checks", tone: "emerald" as const },
  { label: "Reconcile", desc: "PO · INV · GRN", tone: "emerald" as const },
  { label: "Firewall", desc: "Preserve conflicts", tone: "amber" as const },
  { label: "Investigate", desc: "LangGraph agents", tone: "violet" as const },
  { label: "Audit Anchor", desc: "EVM hash proof", tone: "emerald" as const },
]

const CAPABILITIES = [
  {
    phase: "01",
    title: "Multi-Tenant RBAC Core",
    desc: "PostgreSQL tenant isolation, bcrypt + JWT rotation, and 6 roles across 50+ granular permissions.",
    icon: Lock,
    glow: "emerald" as const,
  },
  {
    phase: "02",
    title: "Document Intelligence",
    desc: "Immutable original storage with SHA-256 provenance, OCR extraction, and strict Decimal validation.",
    icon: FileSearch,
    glow: "violet" as const,
  },
  {
    phase: "03",
    title: "Deterministic Reconciliation",
    desc: "Tolerance-aware matching across Purchase Orders, Invoices, GRNs, Bank Statements, and GST filings.",
    icon: Scale,
    glow: "emerald" as const,
  },
  {
    phase: "04",
    title: "Agentic Investigation",
    desc: "LangGraph-orchestrated agents produce competing hypotheses, evidence gaps, and clarification drafts.",
    icon: Bot,
    glow: "violet" as const,
  },
  {
    phase: "05",
    title: "Contradiction Firewall",
    desc: "Conflicting claims are never buried behind balanced totals — original evidence stays preserved.",
    icon: ShieldAlert,
    glow: "amber" as const,
  },
  {
    phase: "06",
    title: "SLM Lab & EVM Integrity",
    desc: "Vendor-split LoRA evaluation paired with independent on-chain hash proofs (integrity, not truth).",
    icon: Blocks,
    glow: "emerald" as const,
  },
]

const GUARANTEES = [
  { icon: ShieldCheck, label: "Evidence-Grounded", detail: "No AI claim becomes fact without source provenance." },
  { icon: ShieldAlert, label: "Contradiction Firewall", detail: "Original conflicting values remain auditable forever." },
  { icon: UserCheck, label: "Human-in-the-Loop", detail: "Financial corrections require explicit human approval." },
  { icon: Cpu, label: "Deterministic Math", detail: "Exact Decimal arithmetic — zero LLM authority on totals." },
]

export default function LandingPage() {
  const rootRef = useRef<HTMLDivElement>(null)
  const navigate = useNavigate()
  const setPreviewMode = useAuthStore((s) => s.setPreviewMode)
  const reduced = useReducedMotion()

  const enterPreview = () => {
    setPreviewMode(true)
    navigate("/dashboard")
  }

  useGSAP(
    () => {
      if (reduced) return

      const tl = gsap.timeline({ defaults: { ease: SHOMEI_EASE.cinematic } })
      tl.from(".hero-stagger", {
        y: 34,
        opacity: 0,
        duration: 0.9,
        stagger: 0.1,
        clearProps: "transform",
      })
        .from(
          ".hero-metric",
          {
            y: 18,
            opacity: 0,
            duration: 0.65,
            stagger: 0.08,
            clearProps: "transform",
          },
          "-=0.45",
        )

      // Flowing pulse across pipeline nodes
      gsap.fromTo(
        ".pipeline-node",
        { borderColor: "rgba(148,163,184,0.14)" },
        {
          borderColor: "rgba(16,185,129,0.55)",
          duration: 0.55,
          stagger: { each: 0.22, repeat: -1, yoyo: true },
          ease: "sine.inOut",
        },
      )

      // Scroll-triggered capability cards
      gsap.from(".capability-card", {
        y: 36,
        opacity: 0,
        duration: 0.75,
        stagger: 0.09,
        ease: SHOMEI_EASE.snappy,
        clearProps: "transform",
        scrollTrigger: {
          trigger: ".capability-grid",
          start: "top 82%",
          once: true,
        },
      })

      gsap.from(".guarantee-item", {
        x: -20,
        opacity: 0,
        duration: 0.65,
        stagger: 0.1,
        ease: SHOMEI_EASE.snappy,
        clearProps: "transform",
        scrollTrigger: {
          trigger: ".guarantees-strip",
          start: "top 85%",
          once: true,
        },
      })
    },
    { scope: rootRef, dependencies: [reduced] },
  )

  return (
    <div ref={rootRef} className="relative min-h-screen overflow-hidden aurora-bg">
      {/* Subtle architectural grid overlay */}
      <div className="pointer-events-none fixed inset-0 bg-grid-slate bg-[size:56px_56px] opacity-60" />

      {/* Glass Header */}
      <header className="sticky top-0 z-40 border-b border-white/[0.07] bg-[#090E16]/75 backdrop-blur-xl">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-6">
          <Link to="/" className="focus:outline-none">
            <Logo />
          </Link>

          <nav className="hidden md:flex items-center gap-7 text-sm text-slate-300">
            <a href="#pipeline" className="transition hover:text-white">Pipeline</a>
            <a href="#architecture" className="transition hover:text-white">Architecture</a>
            <a href="#guarantees" className="transition hover:text-white">Guarantees</a>
          </nav>

          <div className="flex items-center gap-2.5">
            <Link to="/login">
              <Button variant="ghost" size="sm">Sign in</Button>
            </Link>
            <Button size="sm" onClick={enterPreview}>
              Open Dashboard
              <ArrowRight className="h-3.5 w-3.5" />
            </Button>
          </div>
        </div>
      </header>

      {/* Hero with interactive Three.js Evidence Core */}
      <section className="relative min-h-[calc(100vh-4rem)] flex items-center">
        <div className="absolute inset-0 z-0">
          <EvidenceCoreScene align="right" intensity={1.15} />
          {/* Left-side scrim for crisp typography contrast */}
          <div className="pointer-events-none absolute inset-0 bg-gradient-to-r from-[#090E16] via-[#090E16]/78 to-transparent lg:w-[64%]" />
          <div className="pointer-events-none absolute inset-x-0 bottom-0 h-32 bg-gradient-to-t from-[#090E16] to-transparent" />
        </div>

        <div className="relative z-10 mx-auto w-full max-w-7xl px-6 py-20 lg:py-24">
          <div className="max-w-2xl">
            <div className="hero-stagger">
              <Badge tone="emerald" pulse>
                <Sparkles className="h-3 w-3" />
                Evidence-Grounded Financial Intelligence
              </Badge>
            </div>

            <h1 className="hero-stagger mt-6 font-display text-4xl font-bold leading-[1.06] tracking-tight text-white sm:text-6xl">
              Audit truth,{" "}
              <span className="text-gradient-brand">never buried</span>{" "}
              behind balanced totals.
            </h1>

            <p className="hero-stagger mt-6 max-w-xl text-base leading-relaxed text-slate-300 sm:text-lg">
              SHOMEI AI combines deterministic financial reconciliation, a LangGraph
              investigation core, an immutable Contradiction Firewall, and on-chain
              SHA-256 integrity proofs inside one precision command center.
            </p>

            <div className="hero-stagger mt-9 flex flex-wrap items-center gap-3.5">
              <Button size="lg" onClick={enterPreview}>
                Enter Command Center
                <ArrowRight className="h-4 w-4" />
              </Button>
              <Link to="/register">
                <Button variant="secondary" size="lg">
                  Create Workspace
                </Button>
              </Link>
            </div>

            <div className="mt-12 grid grid-cols-3 gap-4 border-t border-white/[0.08] pt-7 max-w-lg">
              <div className="hero-metric">
                <div className="font-mono text-2xl font-semibold text-emerald-300 tabular-nums">6 × 50+</div>
                <div className="mt-1 text-xs text-slate-400">RBAC roles &amp; perms</div>
              </div>
              <div className="hero-metric">
                <div className="font-mono text-2xl font-semibold text-violet-300 tabular-nums">7 Agents</div>
                <div className="mt-1 text-xs text-slate-400">LangGraph workflow</div>
              </div>
              <div className="hero-metric">
                <div className="font-mono text-2xl font-semibold text-amber-300 tabular-nums">SHA-256</div>
                <div className="mt-1 text-xs text-slate-400">Hash ≠ truth guarantee</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Pipeline Strip */}
      <section id="pipeline" className="relative z-10 mx-auto max-w-7xl px-6 py-16">
        <div className="mb-8 flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="font-mono text-xs uppercase tracking-[0.2em] text-emerald-400">
              End-to-End Integrity Flow
            </p>
            <h2 className="mt-2 font-display text-2xl font-bold text-white sm:text-3xl">
              From raw document bytes to verifiable audit proof
            </h2>
          </div>
          <span className="text-xs text-slate-400">Deterministic checks gate every AI step</span>
        </div>

        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-7">
          {PIPELINE_STEPS.map((step, i) => (
            <div
              key={step.label}
              className="pipeline-node glass-subtle rounded-xl p-4 transition-colors"
            >
              <div className="flex items-center justify-between">
                <span className="font-mono text-[10px] text-slate-500">0{i + 1}</span>
                <span
                  className={`h-2 w-2 rounded-full ${
                    step.tone === "emerald"
                      ? "bg-emerald-400"
                      : step.tone === "violet"
                      ? "bg-violet-400"
                      : "bg-amber-400"
                  }`}
                />
              </div>
              <div className="mt-3 font-display text-sm font-semibold text-white">{step.label}</div>
              <div className="mt-1 text-[11px] text-slate-400">{step.desc}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Architecture Capabilities */}
      <section id="architecture" className="relative z-10 mx-auto max-w-7xl px-6 py-16">
        <div className="max-w-xl">
          <p className="font-mono text-xs uppercase tracking-[0.2em] text-violet-400">
            Platform Architecture
          </p>
          <h2 className="mt-2 font-display text-3xl font-bold text-white sm:text-4xl">
            Engineered for high-stakes financial investigation
          </h2>
        </div>

        <div className="capability-grid mt-10 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {CAPABILITIES.map(({ phase, title, desc, icon: Icon, glow }) => (
            <GlassCard key={phase} glow={glow} className="capability-card p-6">
              <div className="flex items-start justify-between">
                <div
                  className={`flex h-11 w-11 items-center justify-center rounded-xl border ${
                    glow === "emerald"
                      ? "border-emerald-400/30 bg-emerald-500/10 text-emerald-300"
                      : glow === "violet"
                      ? "border-violet-400/30 bg-violet-500/10 text-violet-300"
                      : "border-amber-400/30 bg-amber-500/10 text-amber-300"
                  }`}
                >
                  <Icon className="h-5 w-5" />
                </div>
                <span className="font-mono text-xs text-slate-500">PHASE {phase}</span>
              </div>
              <h3 className="mt-5 font-display text-lg font-semibold text-white">{title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-400">{desc}</p>
            </GlassCard>
          ))}
        </div>
      </section>

      {/* Guarantees */}
      <section id="guarantees" className="relative z-10 mx-auto max-w-7xl px-6 py-16 pb-24">
        <GlassCard spotlight={false} className="guarantees-strip p-8 lg:p-10">
          <div className="grid gap-8 lg:grid-cols-4">
            {GUARANTEES.map(({ icon: Icon, label, detail }) => (
              <div key={label} className="guarantee-item">
                <div className="flex items-center gap-2.5 text-emerald-300">
                  <Icon className="h-[18px] w-[18px]" />
                  <span className="font-display text-sm font-semibold text-white">{label}</span>
                </div>
                <p className="mt-2.5 text-xs leading-relaxed text-slate-400">{detail}</p>
              </div>
            ))}
          </div>

          <div className="mt-8 flex flex-col items-start justify-between gap-4 border-t border-white/[0.08] pt-7 sm:flex-row sm:items-center">
            <div>
              <div className="font-display text-lg font-semibold text-white">
                Explore the live 3D Evidence Network
              </div>
              <p className="text-xs text-slate-400">
                Inspect interactive PO · Invoice · GRN · Firewall · On-Chain nodes in preview mode or sign in to the live Stage 1 API.
              </p>
            </div>
            <Button onClick={enterPreview}>
              Launch Preview
              <ArrowRight className="h-4 w-4" />
            </Button>
          </div>
        </GlassCard>
      </section>
    </div>
  )
}
