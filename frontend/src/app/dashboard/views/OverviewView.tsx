import { useRef, useState } from "react"
import { Link } from "react-router-dom"
import {
  Activity,
  ArrowUpRight,
  Blocks,
  FileCheck2,
  Scale,
  ShieldAlert,
} from "lucide-react"
import { EvidenceGraph3D } from "@/shared/three/EvidenceGraph3D"
import { GlassCard } from "@/shared/ui/GlassCard"
import { Badge } from "@/shared/ui/Badge"
import { AnimatedCounter } from "@/shared/ui/AnimatedCounter"
import {
  AGENT_PIPELINE,
  EVIDENCE_NODES,
  type EvidenceNodeData,
} from "@/data/previewData"
import { gsap, SHOMEI_EASE, useGSAP } from "@/shared/motion/gsapConfig"
import { useReducedMotion } from "@/shared/motion/useReducedMotion"

const SPARKS = [
  "M0,22 L12,18 L24,20 L36,12 L48,14 L60,7 L72,10 L84,4",
  "M0,18 L12,16 L24,14 L36,15 L48,10 L60,8 L72,6 L84,5",
  "M0,10 L12,16 L24,12 L36,20 L48,18 L60,14 L72,16 L84,12",
  "M0,24 L12,20 L24,16 L36,16 L48,11 L60,9 L72,6 L84,3",
]

export default function OverviewView() {
  const containerRef = useRef<HTMLDivElement>(null)
  const [selectedNode, setSelectedNode] = useState<EvidenceNodeData>(EVIDENCE_NODES[5]) // Firewall selected by default
  const reduced = useReducedMotion()

  useGSAP(
    () => {
      if (reduced) return
      gsap.from(".kpi-card", {
        y: 22,
        opacity: 0,
        duration: 0.65,
        stagger: 0.08,
        ease: SHOMEI_EASE.snappy,
        clearProps: "transform",
      })
      gsap.from(".spark-path", {
        strokeDashoffset: 120,
        duration: 1.35,
        ease: SHOMEI_EASE.cinematic,
        stagger: 0.1,
      })
      gsap.from(".match-bar", {
        scaleX: 0,
        transformOrigin: "left center",
        duration: 0.95,
        stagger: 0.12,
        ease: SHOMEI_EASE.cinematic,
      })
    },
    { scope: containerRef, dependencies: [reduced] },
  )

  const kpis = [
    {
      label: "Verified Documents",
      value: 128,
      decimals: 0,
      suffix: "",
      delta: "+14% this week",
      icon: FileCheck2,
      color: "#10B981",
      glow: "emerald" as const,
      spark: SPARKS[0],
    },
    {
      label: "Deterministic Match Rate",
      value: 94.6,
      decimals: 1,
      suffix: "%",
      delta: "Decimal verified",
      icon: Scale,
      color: "#34D399",
      glow: "emerald" as const,
      spark: SPARKS[1],
    },
    {
      label: "Open Contradictions",
      value: 1,
      decimals: 0,
      suffix: "",
      delta: "Δ ₹28,800 preserved",
      icon: ShieldAlert,
      color: "#F59E0B",
      glow: "amber" as const,
      spark: SPARKS[2],
    },
    {
      label: "On-Chain Hash Proofs",
      value: 42,
      decimals: 0,
      suffix: "",
      delta: "EVM anchored",
      icon: Blocks,
      color: "#8B7CF6",
      glow: "violet" as const,
      spark: SPARKS[3],
    },
  ]

  const statusTone = (status: EvidenceNodeData["status"]) =>
    status === "verified"
      ? "emerald"
      : status === "contradiction"
      ? "amber"
      : status === "partial"
      ? "slate"
      : "violet"

  return (
    <div ref={containerRef} className="space-y-6">
      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {kpis.map(({ label, value, decimals, suffix, delta, icon: Icon, color, glow, spark }) => (
          <GlassCard key={label} glow={glow} className="kpi-card p-5">
            <div className="flex items-start justify-between">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-white/[0.04] border border-white/[0.08]">
                <Icon className="h-[18px] w-[18px]" style={{ color }} />
              </div>
              <svg viewBox="0 0 84 28" className="h-7 w-20 overflow-visible" aria-hidden="true">
                <path
                  className="spark-path"
                  d={spark}
                  fill="none"
                  stroke={color}
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeDasharray="120"
                  strokeDashoffset="0"
                />
              </svg>
            </div>
            <div className="mt-4 font-display text-3xl font-bold text-white">
              <AnimatedCounter value={value} decimals={decimals} suffix={suffix} />
            </div>
            <div className="mt-1 flex items-center justify-between text-xs">
              <span className="text-slate-400">{label}</span>
              <span className="font-mono text-[10px]" style={{ color }}>
                {delta}
              </span>
            </div>
          </GlassCard>
        ))}
      </div>

      {/* Main 3D Evidence Network + Inspector */}
      <div className="grid gap-5 xl:grid-cols-3">
        <GlassCard spotlight={false} className="xl:col-span-2 p-5">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <div className="flex items-center gap-2">
                <h2 className="font-display text-base font-semibold text-white">
                  3D Evidence &amp; Reconciliation Network
                </h2>
                <Badge tone="violet">Case #409</Badge>
              </div>
              <p className="mt-0.5 text-xs text-slate-400">
                Drag to orbit · Scroll to zoom · Click any node to inspect provenance
              </p>
            </div>
            <Link
              to="/investigation"
              className="inline-flex items-center gap-1 text-xs font-medium text-emerald-400 hover:text-emerald-300"
            >
              Full Investigation
              <ArrowUpRight className="h-3.5 w-3.5" />
            </Link>
          </div>
          <EvidenceGraph3D
            selectedId={selectedNode.id}
            onSelect={setSelectedNode}
            height={390}
          />
        </GlassCard>

        {/* Inspector Panel */}
        <GlassCard glow={selectedNode.status === "contradiction" ? "amber" : "emerald"} className="flex flex-col p-5">
          <div className="flex items-center justify-between">
            <span className="font-mono text-[10px] uppercase tracking-[0.2em] text-slate-500">
              Node Inspector
            </span>
            <Badge tone={statusTone(selectedNode.status)} pulse={selectedNode.status === "contradiction"}>
              {selectedNode.status}
            </Badge>
          </div>

          <h3 className="mt-3 font-display text-xl font-bold text-white">{selectedNode.label}</h3>
          {selectedNode.amount && (
            <div className="mt-2 font-mono text-2xl font-semibold text-emerald-300 tabular-nums">
              {selectedNode.amount}
            </div>
          )}

          <p className="mt-3 text-sm leading-relaxed text-slate-300">{selectedNode.summary}</p>

          <div className="mt-5 space-y-2.5 border-t border-white/[0.08] pt-4 text-xs">
            <div className="flex items-center justify-between">
              <span className="text-slate-400">Category</span>
              <span className="font-mono uppercase text-slate-200">{selectedNode.category}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-400">Source ref</span>
              <span className="font-mono text-slate-200">{selectedNode.sourceRef}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-400">SHA-256 digest</span>
              <span className="font-mono text-emerald-300">{selectedNode.hash}</span>
            </div>
            <div className="pt-1">
              <div className="mb-1 flex items-center justify-between">
                <span className="text-slate-400">Extraction confidence</span>
                <span className="font-mono text-white">{(selectedNode.confidence * 100).toFixed(0)}%</span>
              </div>
              <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-emerald-500 to-violet-400 transition-all duration-500"
                  style={{ width: `${selectedNode.confidence * 100}%` }}
                />
              </div>
            </div>
          </div>

          <div className="mt-auto pt-5 flex flex-wrap gap-1.5">
            {EVIDENCE_NODES.map((n) => (
              <button
                key={n.id}
                type="button"
                onClick={() => setSelectedNode(n)}
                className={`rounded-md border px-2 py-1 font-mono text-[10px] transition ${
                  n.id === selectedNode.id
                    ? "border-emerald-400/50 bg-emerald-500/15 text-emerald-200"
                    : "border-white/[0.08] bg-white/[0.02] text-slate-400 hover:text-white"
                }`}
              >
                {n.shortLabel}
              </button>
            ))}
          </div>
        </GlassCard>
      </div>

      {/* Bottom Split: Contradiction Firewall + Reconciliation Breakdown */}
      <div className="grid gap-5 lg:grid-cols-2">
        <GlassCard glow="amber" className="p-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <ShieldAlert className="h-[18px] w-[18px] text-amber-400" />
              <h3 className="font-display text-base font-semibold text-white">
                Contradiction Firewall · Snapshot #CF-09
              </h3>
            </div>
            <Badge tone="amber" pulse>Preserved</Badge>
          </div>
          <p className="mt-2 text-xs text-slate-400">
            Conflicting source values remain permanently side-by-side and require human approval to resolve.
          </p>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            <div className="rounded-xl border border-emerald-400/25 bg-emerald-500/[0.06] p-3.5">
              <div className="font-mono text-[10px] uppercase text-emerald-300">PO-1042 + GRN-887 + GSTR-2B</div>
              <div className="mt-1 font-mono text-xl font-bold text-white tabular-nums">₹4,80,000.00</div>
              <div className="mt-1 text-[11px] text-slate-400">120 units authorized &amp; received</div>
            </div>
            <div className="rounded-xl border border-amber-400/30 bg-amber-500/[0.08] p-3.5">
              <div className="font-mono text-[10px] uppercase text-amber-300">Vendor Invoice INV-2048</div>
              <div className="mt-1 font-mono text-xl font-bold text-white tabular-nums">₹5,08,800.00</div>
              <div className="mt-1 text-[11px] text-amber-200/80">Δ +₹28,800.00 flagged (+6.0%)</div>
            </div>
          </div>
        </GlassCard>

        <GlassCard className="p-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Activity className="h-[18px] w-[18px] text-violet-400" />
              <h3 className="font-display text-base font-semibold text-white">
                Reconciliation Outcome Breakdown
              </h3>
            </div>
            <span className="font-mono text-xs text-slate-400">134 cases</span>
          </div>
          <div className="mt-4 space-y-3.5">
            {[
              { label: "Matched (within tolerance)", count: 112, pct: 83.6, color: "from-emerald-500 to-teal-400" },
              { label: "Partial Match (held balance)", count: 15, pct: 11.2, color: "from-sky-500 to-violet-400" },
              { label: "Mismatch / Firewall Flagged", count: 7, pct: 5.2, color: "from-amber-500 to-rose-400" },
            ].map((row) => (
              <div key={row.label}>
                <div className="mb-1.5 flex items-center justify-between text-xs">
                  <span className="text-slate-300">{row.label}</span>
                  <span className="font-mono text-slate-200 tabular-nums">
                    {row.count} ({row.pct}%)
                  </span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-slate-800/90">
                  <div
                    className={`match-bar h-full rounded-full bg-gradient-to-r ${row.color}`}
                    style={{ width: `${row.pct}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </div>

      {/* 7-Agent Pipeline Rail */}
      <GlassCard spotlight={false} className="p-5">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="font-display text-base font-semibold text-white">
            LangGraph 7-Agent Investigation Pipeline
          </h3>
          <span className="font-mono text-[11px] text-slate-400">Preview trace · Case #409</span>
        </div>
        <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-7">
          {AGENT_PIPELINE.map((agent, i) => (
            <div
              key={agent.name}
              className={`rounded-xl border p-3 ${
                agent.status === "flagged"
                  ? "border-amber-400/35 bg-amber-500/[0.08]"
                  : agent.status === "active"
                  ? "border-violet-400/40 bg-violet-500/[0.09]"
                  : agent.status === "awaiting"
                  ? "border-sky-400/30 bg-sky-500/[0.06]"
                  : "border-emerald-400/20 bg-emerald-500/[0.05]"
              }`}
            >
              <div className="flex items-center justify-between font-mono text-[10px]">
                <span className="text-slate-400">A{i + 1}</span>
                <span className="text-slate-300">{agent.latency}</span>
              </div>
              <div className="mt-2 text-xs font-semibold text-white leading-snug">{agent.name}</div>
              <div className="mt-1 text-[10px] text-slate-400">{agent.role}</div>
            </div>
          ))}
        </div>
      </GlassCard>
    </div>
  )
}
