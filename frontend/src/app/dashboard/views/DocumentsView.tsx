import { type DragEvent, useRef, useState } from "react"
import { FileUp, Check, Copy, FileText, Hash } from "lucide-react"
import { computeSha256Hex } from "@/core/authService"
import { SAMPLE_DOCUMENTS } from "@/data/previewData"
import { GlassCard } from "@/shared/ui/GlassCard"
import { Badge } from "@/shared/ui/Badge"

interface LocalDoc {
  id: string
  name: string
  type: string
  vendor: string
  amount: string
  date: string
  status: "verified" | "partial" | "contradiction"
  confidence: number
  sha256: string
  isLocal?: boolean
}

export default function DocumentsView() {
  const inputRef = useRef<HTMLInputElement>(null)
  const [docs, setDocs] = useState<LocalDoc[]>(SAMPLE_DOCUMENTS)
  const [isDragging, setIsDragging] = useState(false)
  const [copiedId, setCopiedId] = useState<string | null>(null)
  const [lastHashed, setLastHashed] = useState<LocalDoc | null>(null)

  const handleFiles = async (files: FileList | null) => {
    if (!files || !files.length) return
    const newDocs: LocalDoc[] = []
    for (const file of Array.from(files)) {
      const sha256 = await computeSha256Hex(file)
      const entry: LocalDoc = {
        id: `LOCAL-${Math.floor(1000 + Math.random() * 9000)}`,
        name: file.name,
        type: file.name.toLowerCase().includes("po") ? "Purchase Order" : "Uploaded Document",
        vendor: "Client-side hash only (preview)",
        amount: `${(file.size / 1024).toFixed(1)} KB`,
        date: new Date().toISOString().slice(0, 10),
        status: "verified",
        confidence: 100,
        sha256,
        isLocal: true,
      }
      newDocs.push(entry)
    }
    setDocs((prev) => [...newDocs, ...prev])
    setLastHashed(newDocs[0])
  }

  const onDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    setIsDragging(false)
    void handleFiles(e.dataTransfer.files)
  }

  const copyHash = async (id: string, sha256: string) => {
    await navigator.clipboard.writeText(sha256)
    setCopiedId(id)
    setTimeout(() => setCopiedId(null), 1600)
  }

  return (
    <div className="space-y-6">
      {/* Real client-side SHA-256 drop zone */}
      <GlassCard
        glow={isDragging ? "emerald" : "none"}
        className={`border-2 border-dashed p-8 text-center transition-all ${
          isDragging ? "border-emerald-400 bg-emerald-500/10" : "border-white/15"
        }`}
        onDragOver={(e) => {
          e.preventDefault()
          setIsDragging(true)
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={onDrop}
      >
        <input
          ref={inputRef}
          type="file"
          multiple
          className="hidden"
          onChange={(e) => void handleFiles(e.target.files)}
        />
        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl border border-emerald-400/30 bg-emerald-500/10 text-emerald-300 shadow-glow-emerald">
          <FileUp className="h-6 w-6" />
        </div>
        <h2 className="mt-4 font-display text-xl font-bold text-white">
          Drop any financial document to compute its real SHA-256 fingerprint
        </h2>
        <p className="mx-auto mt-1.5 max-w-lg text-xs text-slate-400">
          Hashing runs locally in your browser via Web Crypto API — zero bytes leave your device. Backend OCR/upload API connects in Stage 2.
        </p>
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          className="mt-5 inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-5 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400"
        >
          <Hash className="h-4 w-4" />
          Select File(s)
        </button>

        {lastHashed && (
          <div className="mx-auto mt-5 max-w-2xl rounded-xl border border-emerald-400/25 bg-[#0A1019]/90 p-3 text-left">
            <div className="flex items-center justify-between text-[11px] text-emerald-300">
              <span>Computed SHA-256 for {lastHashed.name}</span>
              <Badge tone="emerald">Web Crypto Verified</Badge>
            </div>
            <div className="mt-1.5 break-all font-mono text-xs text-slate-100">
              {lastHashed.sha256}
            </div>
          </div>
        )}
      </GlassCard>

      {/* Document Table */}
      <GlassCard spotlight={false} className="overflow-hidden">
        <div className="flex items-center justify-between border-b border-white/[0.08] px-5 py-4">
          <div className="flex items-center gap-2">
            <FileText className="h-4 w-4 text-emerald-400" />
            <h3 className="font-display text-base font-semibold text-white">Document Vault</h3>
          </div>
          <span className="font-mono text-xs text-slate-400">{docs.length} records</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full min-w-[720px] text-left text-xs">
            <thead className="border-b border-white/[0.06] bg-white/[0.02] font-mono text-[10px] uppercase tracking-wider text-slate-400">
              <tr>
                <th className="px-5 py-3">Document</th>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Amount / Size</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">SHA-256</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.05]">
              {docs.map((doc) => (
                <tr key={doc.id} className="transition hover:bg-white/[0.025]">
                  <td className="px-5 py-3.5">
                    <div className="font-medium text-white">{doc.name}</div>
                    <div className="mt-0.5 text-[11px] text-slate-400">
                      {doc.vendor} · {doc.date}
                    </div>
                  </td>
                  <td className="px-4 py-3.5 text-slate-300">{doc.type}</td>
                  <td className="px-4 py-3.5 font-mono text-slate-100 tabular-nums">{doc.amount}</td>
                  <td className="px-4 py-3.5">
                    <Badge
                      tone={
                        doc.isLocal
                          ? "violet"
                          : doc.status === "verified"
                          ? "emerald"
                          : doc.status === "contradiction"
                          ? "amber"
                          : "slate"
                      }
                    >
                      {doc.isLocal ? "Hashed Locally" : doc.status}
                    </Badge>
                  </td>
                  <td className="px-4 py-3.5">
                    <button
                      type="button"
                      onClick={() => void copyHash(doc.id, doc.sha256)}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-white/[0.08] bg-white/[0.03] px-2.5 py-1 font-mono text-[11px] text-emerald-300 transition hover:border-emerald-400/40"
                    >
                      {doc.sha256.slice(0, 12)}…{doc.sha256.slice(-6)}
                      {copiedId === doc.id ? <Check className="h-3 w-3" /> : <Copy className="h-3 w-3 text-slate-400" />}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </GlassCard>
    </div>
  )
}
