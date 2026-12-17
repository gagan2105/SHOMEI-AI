import { useState } from "react"
import { Blocks, CheckCircle2, ShieldAlert, Search } from "lucide-react"
import { computeSha256Hex } from "@/core/authService"
import { SAMPLE_DOCUMENTS } from "@/data/previewData"
import { GlassCard } from "@/shared/ui/GlassCard"
import { Badge } from "@/shared/ui/Badge"
import { Button } from "@/shared/ui/Button"

export default function BlockchainView() {
  const [hashInput, setHashInput] = useState(SAMPLE_DOCUMENTS[1].sha256)
  const [result, setResult] = useState<{ matched: boolean; docName?: string; checkedHash: string } | null>(null)

  const verify = (hash: string) => {
    const clean = hash.trim().toLowerCase().replace(/^0x/, "")
    const hit = SAMPLE_DOCUMENTS.find((d) => d.sha256.toLowerCase() === clean)
    setResult({ matched: Boolean(hit), docName: hit?.name, checkedHash: clean })
  }

  const verifyFile = async (file: File | undefined) => {
    if (!file) return
    const digest = await computeSha256Hex(file)
    setHashInput(digest)
    verify(digest)
  }

  return (
    <div className="space-y-6">
      <GlassCard spotlight={false} className="border-amber-400/20 bg-amber-500/[0.04] p-4">
        <div className="flex items-start gap-3 text-xs text-amber-200/90">
          <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
          <span>
            <strong>Core Principle — Hash Proof ≠ Document Truth:</strong> Matching a SHA-256 digest proves bytes have not changed since registration. It does not prove financial accuracy or override AI/human audit review.
          </span>
        </div>
      </GlassCard>

      <GlassCard className="p-6">
        <div className="flex items-center gap-2 font-display text-lg font-bold text-white">
          <Blocks className="h-5 w-5 text-emerald-400" />
          Verify SHA-256 Digest (Sample Registry Preview)
        </div>
        <p className="mt-1 text-xs text-slate-400">
          Paste any SHA-256 hash or upload a file to hash locally and check against the sample registry. Live EVM Anvil integration arrives in Stage 4.
        </p>

        <div className="mt-5 flex flex-col gap-3 sm:flex-row">
          <input
            type="text"
            value={hashInput}
            onChange={(e) => setHashInput(e.target.value)}
            placeholder="64-char SHA-256 hex digest"
            className="flex-1 rounded-xl border border-white/10 bg-[#0A1019] px-4 py-2.5 font-mono text-xs text-emerald-200 outline-none focus:border-emerald-400/50"
          />
          <Button onClick={() => verify(hashInput)}>
            <Search className="h-4 w-4" />
            Verify Digest
          </Button>
          <label className="inline-flex cursor-pointer items-center justify-center rounded-xl border border-white/10 bg-slate-800/80 px-4 py-2.5 text-xs font-medium text-slate-200 transition hover:bg-slate-700/80">
            Hash File
            <input
              type="file"
              className="hidden"
              onChange={(e) => void verifyFile(e.target.files?.[0])}
            />
          </label>
        </div>

        {result && (
          <div
            className={`mt-5 rounded-xl border p-4 text-xs ${
              result.matched
                ? "border-emerald-400/35 bg-emerald-500/10 text-emerald-100"
                : "border-rose-400/35 bg-rose-500/10 text-rose-100"
            }`}
          >
            <div className="flex items-center gap-2 font-semibold">
              <CheckCircle2 className="h-4 w-4" />
              {result.matched
                ? `Digest found in sample registry: ${result.docName}`
                : "Digest not found in sample registry"}
            </div>
            <div className="mt-1.5 break-all font-mono text-[11px] opacity-85">
              {result.checkedHash}
            </div>
          </div>
        )}
      </GlassCard>

      <div className="grid gap-4 md:grid-cols-2">
        {SAMPLE_DOCUMENTS.slice(0, 4).map((doc, idx) => (
          <GlassCard key={doc.id} glow="emerald" className="p-4">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[11px] text-slate-400">Block #{14209 - idx}</span>
              <Badge tone="emerald">Sample Anchor</Badge>
            </div>
            <div className="mt-2 font-medium text-white">{doc.name}</div>
            <div className="mt-1 break-all font-mono text-[10px] text-emerald-300/90">{doc.sha256}</div>
          </GlassCard>
        ))}
      </div>
    </div>
  )
}
