import { useState } from "react"
import { SlidersHorizontal } from "lucide-react"
import { RECON_ROWS } from "@/data/previewData"
import { GlassCard } from "@/shared/ui/GlassCard"
import { Badge } from "@/shared/ui/Badge"

function formatInr(val: number): string {
  return `₹${val.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

export default function ReconciliationView() {
  const [tolerancePct, setTolerancePct] = useState(1.0)

  const evaluate = (po: number, inv: number) => {
    const diff = Math.abs(inv - po)
    const pct = po === 0 ? 100 : (diff / po) * 100
    if (diff === 0) return { status: "matched" as const, diff, pct }
    if (pct <= tolerancePct) return { status: "partial_match" as const, diff, pct }
    return { status: "mismatch" as const, diff, pct }
  }

  return (
    <div className="space-y-6">
      <GlassCard spotlight={false} className="p-5">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="flex items-center gap-2 text-white font-display text-base font-semibold">
              <SlidersHorizontal className="h-4 w-4 text-emerald-400" />
              Deterministic Tolerance Simulator
            </div>
            <p className="mt-1 text-xs text-slate-400">
              Adjust percentage tolerance to see exact numeric matching update instantly — zero LLM arithmetic.
            </p>
          </div>
          <div className="flex items-center gap-4">
            <input
              type="range"
              min="0"
              max="8"
              step="0.25"
              value={tolerancePct}
              onChange={(e) => setTolerancePct(parseFloat(e.target.value))}
              className="w-44 accent-emerald-400"
              aria-label="Amount tolerance percentage"
            />
            <span className="w-16 rounded-lg border border-emerald-400/30 bg-emerald-500/10 py-1 text-center font-mono text-sm font-semibold text-emerald-300 tabular-nums">
              {tolerancePct.toFixed(2)}%
            </span>
          </div>
        </div>
      </GlassCard>

      <GlassCard spotlight={false} className="overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[780px] text-left text-xs">
            <thead className="border-b border-white/[0.08] bg-white/[0.02] font-mono text-[10px] uppercase tracking-wider text-slate-400">
              <tr>
                <th className="px-5 py-3.5">Case &amp; Vendor</th>
                <th className="px-4 py-3.5 text-right">PO Total</th>
                <th className="px-4 py-3.5 text-right">Invoice</th>
                <th className="px-4 py-3.5 text-center">GRN Qty</th>
                <th className="px-4 py-3.5 text-right">Bank Paid</th>
                <th className="px-4 py-3.5 text-right">Δ Variance</th>
                <th className="px-5 py-3.5 text-right">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.05]">
              {RECON_ROWS.map((row) => {
                const { status, diff, pct } = evaluate(row.poAmount, row.invoiceAmount)
                return (
                  <tr key={row.id} className="transition hover:bg-white/[0.025]">
                    <td className="px-5 py-4">
                      <div className="font-mono text-[11px] text-emerald-300">{row.id}</div>
                      <div className="font-medium text-white">{row.vendor}</div>
                    </td>
                    <td className="px-4 py-4 text-right font-mono text-slate-200 tabular-nums">
                      {formatInr(row.poAmount)}
                    </td>
                    <td className="px-4 py-4 text-right font-mono text-white tabular-nums">
                      {formatInr(row.invoiceAmount)}
                    </td>
                    <td className="px-4 py-4 text-center font-mono text-slate-300">{row.grnQty}</td>
                    <td className="px-4 py-4 text-right font-mono text-slate-300 tabular-nums">
                      {formatInr(row.bankPaid)}
                    </td>
                    <td className="px-4 py-4 text-right font-mono tabular-nums">
                      <span className={diff === 0 ? "text-emerald-300" : pct <= tolerancePct ? "text-sky-300" : "text-amber-300"}>
                        {diff === 0 ? "₹0.00" : `${formatInr(diff)} (${pct.toFixed(2)}%)`}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-right">
                      <Badge
                        tone={status === "matched" ? "emerald" : status === "partial_match" ? "violet" : "amber"}
                        pulse={status === "mismatch"}
                      >
                        {status}
                      </Badge>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </GlassCard>
    </div>
  )
}
