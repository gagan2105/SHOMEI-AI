import { useRef } from "react"
import { Cpu } from "lucide-react"
import { SLM_BENCHMARKS } from "@/data/previewData"
import { GlassCard } from "@/shared/ui/GlassCard"
import { Badge } from "@/shared/ui/Badge"
import { gsap, SHOMEI_EASE, useGSAP } from "@/shared/motion/gsapConfig"
import { useReducedMotion } from "@/shared/motion/useReducedMotion"

export default function SlmView() {
  const ref = useRef<HTMLDivElement>(null)
  const reduced = useReducedMotion()

  useGSAP(
    () => {
      if (reduced) return
      gsap.from(".slm-bar", {
        scaleX: 0,
        transformOrigin: "left center",
        duration: 1.0,
        stagger: 0.1,
        ease: SHOMEI_EASE.cinematic,
      })
    },
    { scope: ref, dependencies: [reduced] },
  )

  return (
    <div ref={ref} className="space-y-6">
      <GlassCard spotlight={false} className="p-5">
        <div className="flex items-center gap-2 font-display text-base font-semibold text-white">
          <Cpu className="h-[18px] w-[18px] text-violet-400" />
          Target Benchmark Profiles (Illustrative — Stage 5 Pending)
        </div>
        <p className="mt-1 text-xs text-slate-400">
          Real training runs and vendor-split leakage tests have not executed yet. Figures below show design comparison targets for the SLM evaluation suite.
        </p>
      </GlassCard>

      <div className="grid gap-5 lg:grid-cols-3">
        {SLM_BENCHMARKS.map((m) => (
          <GlassCard key={m.name} glow={m.tone === "emerald" ? "emerald" : m.tone === "violet" ? "violet" : "none"} className="p-5">
            <div className="flex items-center justify-between">
              <Badge tone={m.tone}>{m.tag}</Badge>
              <span className="font-mono text-[11px] text-slate-400">{m.sizeLabel}</span>
            </div>
            <h3 className="mt-4 font-display text-lg font-bold text-white">{m.name}</h3>

            <div className="mt-5 space-y-4 text-xs">
              <div>
                <div className="mb-1 flex justify-between">
                  <span className="text-slate-400">Field Accuracy (target)</span>
                  <span className="font-mono text-white">{m.fieldAccuracy}%</span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                  <div
                    className={`slm-bar h-full rounded-full ${
                      m.tone === "emerald"
                        ? "bg-emerald-400"
                        : m.tone === "violet"
                        ? "bg-violet-400"
                        : "bg-slate-400"
                    }`}
                    style={{ width: `${m.fieldAccuracy}%` }}
                  />
                </div>
              </div>

              <div>
                <div className="mb-1 flex justify-between">
                  <span className="text-slate-400">JSON Validity (target)</span>
                  <span className="font-mono text-white">{m.jsonValidity}%</span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                  <div
                    className="slm-bar h-full rounded-full bg-gradient-to-r from-emerald-500 to-teal-300"
                    style={{ width: `${m.jsonValidity}%` }}
                  />
                </div>
              </div>

              <div className="flex items-center justify-between border-t border-white/[0.08] pt-3">
                <span className="text-slate-400">Median Latency</span>
                <span className="font-mono text-emerald-300">{m.latencyMs} ms</span>
              </div>
            </div>
          </GlassCard>
        ))}
      </div>
    </div>
  )
}
