import { useRef, useState } from "react"
import { CheckCircle2, Mail, ShieldAlert, ThumbsDown, ThumbsUp } from "lucide-react"
import { EVIDENCE_NODES, HYPOTHESES, type EvidenceNodeData } from "@/data/previewData"
import { EvidenceGraph3D } from "@/shared/three/EvidenceGraph3D"
import { GlassCard } from "@/shared/ui/GlassCard"
import { Badge } from "@/shared/ui/Badge"
import { Button } from "@/shared/ui/Button"
import { gsap, SHOMEI_EASE, useGSAP } from "@/shared/motion/gsapConfig"
import { useReducedMotion } from "@/shared/motion/useReducedMotion"

export default function InvestigationView() {
  const ref = useRef<HTMLDivElement>(null)
  const [selectedNode, setSelectedNode] = useState<EvidenceNodeData>(EVIDENCE_NODES[6])
  const [decision, setDecision] = useState<"none" | "approved" | "clarify" | "rejected">("none")
  const reduced = useReducedMotion()

  useGSAP(
    () => {
      if (reduced) return
      gsap.from(".hyp-bar", {
        scaleX: 0,
        transformOrigin: "left center",
        duration: 0.9,
        stagger: 0.14,
        ease: SHOMEI_EASE.cinematic,
      })
    },
    { scope: ref, dependencies: [reduced] },
  )

  return (
    <div ref={ref} className="space-y-6">
      <GlassCard spotlight={false} className="p-5">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="font-display text-lg font-bold text-white">
              Case #409 · Kuroda Precision ₹28,800 Variance
            </h2>
            <p className="text-xs text-slate-400">
              Interactive 3D evidence topology — selected: <span className="font-mono text-emerald-300">{selectedNode.label}</span>
            </p>
          </div>
          <Badge tone="amber" pulse>Awaiting Human Decision</Badge>
        </div>
        <EvidenceGraph3D selectedId={selectedNode.id} onSelect={setSelectedNode} height={420} />
      </GlassCard>

      {/* Competing Hypotheses */}
      <div className="grid gap-4 lg:grid-cols-3">
        {HYPOTHESES.map((hyp) => (
          <GlassCard
            key={hyp.id}
            glow={hyp.status === "primary" ? "violet" : "none"}
            className="flex flex-col p-5"
          >
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs text-slate-400">{hyp.id}</span>
              <Badge tone={hyp.status === "primary" ? "violet" : "slate"}>
                {hyp.probability}% weight
              </Badge>
            </div>
            <h3 className="mt-3 font-display text-base font-semibold text-white">{hyp.title}</h3>
            <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-slate-800">
              <div
                className={`hyp-bar h-full rounded-full ${
                  hyp.status === "primary"
                    ? "bg-gradient-to-r from-violet-500 to-emerald-400"
                    : "bg-slate-500"
                }`}
                style={{ width: `${hyp.probability}%` }}
              />
            </div>

            <div className="mt-4 space-y-2 text-[11px]">
              <div className="font-mono uppercase text-emerald-400">Supporting</div>
              {hyp.supporting.map((s) => (
                <div key={s} className="text-slate-300">• {s}</div>
              ))}
              <div className="pt-1 font-mono uppercase text-amber-400">Opposing</div>
              {hyp.opposing.map((o) => (
                <div key={o} className="text-slate-400">• {o}</div>
              ))}
            </div>

            <div className="mt-auto pt-4 text-[11px] text-slate-300 border-t border-white/[0.08]">
              <span className="font-mono text-slate-500">NEXT BEST ACTION: </span>
              {hyp.nextAction}
            </div>
          </GlassCard>
        ))}
      </div>

      {/* Human-in-the-loop Gate */}
      <GlassCard glow={decision === "approved" ? "emerald" : "amber"} className="p-5">
        <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <div className="flex items-center gap-2 text-white font-display text-base font-semibold">
              <ShieldAlert className="h-[18px] w-[18px] text-amber-400" />
              Human Approval Gate (Required)
            </div>
            <p className="mt-1 text-xs text-slate-400">
              Agents never auto-adjust financial records. Choose an explicit reviewer action (local preview state).
            </p>
          </div>
          <div className="flex flex-wrap gap-2.5">
            <Button variant="primary" size="sm" onClick={() => setDecision("approved")}>
              <ThumbsUp className="h-3.5 w-3.5" />
              Approve Hold (₹28,800)
            </Button>
            <Button variant="secondary" size="sm" onClick={() => setDecision("clarify")}>
              <Mail className="h-3.5 w-3.5" />
              Draft Supplier Inquiry
            </Button>
            <Button variant="danger" size="sm" onClick={() => setDecision("rejected")}>
              <ThumbsDown className="h-3.5 w-3.5" />
              Reject Hypothesis
            </Button>
          </div>
        </div>

        {decision !== "none" && (
          <div className="mt-4 flex items-center gap-2 rounded-xl border border-emerald-400/30 bg-emerald-500/10 px-4 py-2.5 text-xs text-emerald-200">
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            <span>
              {decision === "approved" && "Preview recorded: Hold ₹28,800 balance pending vendor credit note. Original INV-2048 preserved."}
              {decision === "clarify" && "Preview recorded: Draft clarification email prepared referencing PO-1042, GRN-887, and INV-2048."}
              {decision === "rejected" && "Preview recorded: Primary hypothesis rejected — case remains open for manual audit review."}
            </span>
          </div>
        )}
      </GlassCard>
    </div>
  )
}
