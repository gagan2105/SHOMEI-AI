import type { ReactNode } from "react"

export type BadgeTone = "emerald" | "violet" | "amber" | "rose" | "slate"

const TONE_CLASSES: Record<BadgeTone, string> = {
  emerald: "bg-emerald-500/[0.12] text-emerald-300 border-emerald-400/25",
  violet: "bg-violet-500/[0.12] text-violet-300 border-violet-400/25",
  amber: "bg-amber-500/[0.12] text-amber-300 border-amber-400/25",
  rose: "bg-rose-500/[0.12] text-rose-300 border-rose-400/25",
  slate: "bg-slate-500/[0.12] text-slate-300 border-slate-400/20",
}

const DOT_CLASSES: Record<BadgeTone, string> = {
  emerald: "bg-emerald-400",
  violet: "bg-violet-400",
  amber: "bg-amber-400",
  rose: "bg-rose-400",
  slate: "bg-slate-400",
}

export function Badge({
  children,
  tone = "slate",
  pulse = false,
  className = "",
}: {
  children: ReactNode
  tone?: BadgeTone
  pulse?: boolean
  className?: string
}) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-medium tracking-wide ${TONE_CLASSES[tone]} ${className}`}
    >
      <span className="relative flex h-1.5 w-1.5">
        {pulse && (
          <span
            className={`absolute inline-flex h-full w-full animate-ping rounded-full opacity-70 ${DOT_CLASSES[tone]}`}
          />
        )}
        <span className={`relative inline-flex h-1.5 w-1.5 rounded-full ${DOT_CLASSES[tone]}`} />
      </span>
      {children}
    </span>
  )
}
