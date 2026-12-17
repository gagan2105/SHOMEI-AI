import type { BrandTone } from "@/components/branding/ShomeiSymbol"

export interface ShomeiWordmarkProps {
  tone?: BrandTone
  size?: "sm" | "md" | "lg" | "hero"
  showTagline?: boolean
  splitLetters?: boolean
  className?: string
}

const SIZE_STYLES = {
  sm: {
    word: "text-[15px] tracking-[0.12em]",
    tag: "text-[7px] tracking-[0.22em] mt-1 gap-1.5",
    dot: "h-[3px] w-[3px]",
  },
  md: {
    word: "text-[19px] tracking-[0.13em]",
    tag: "text-[7.5px] tracking-[0.24em] mt-1 gap-1.5",
    dot: "h-[3px] w-[3px]",
  },
  lg: {
    word: "text-[28px] sm:text-[34px] tracking-[0.12em]",
    tag: "text-[9.5px] sm:text-[10.5px] tracking-[0.28em] mt-2 gap-2.5",
    dot: "h-1 w-1",
  },
  hero: {
    word: "text-[34px] sm:text-[48px] md:text-[58px] tracking-[0.11em]",
    tag: "text-[9.5px] sm:text-[12px] tracking-[0.32em] mt-2.5 gap-3",
    dot: "h-1.5 w-1.5",
  },
} as const

const BRAND_WORD = "SHOMEI"

export function ShomeiWordmark({
  tone = "dark",
  size = "md",
  showTagline = false,
  splitLetters = false,
  className = "",
}: ShomeiWordmarkProps) {
  const s = SIZE_STYLES[size]
  const primaryText = tone === "dark" ? "text-[#F1F5F9]" : "text-[#080F20]"
  const tagText = tone === "dark" ? "text-[#CBD5E1]/85" : "text-[#334155]"

  return (
    <div className={`inline-flex flex-col leading-none select-none ${className}`} data-brand-wordmark="">
      <div className={`inline-flex items-baseline font-wordmark font-semibold ${s.word}`}>
        <span className={primaryText}>
          {splitLetters
            ? BRAND_WORD.split("").map((ch, idx) => (
                <span key={`${ch}-${idx}`} className="inline-block" data-wordmark-letter="">
                  {ch}
                </span>
              ))
            : BRAND_WORD}
        </span>
        <span
          className="ml-[0.26em] bg-gradient-to-r from-[#10BFA9] to-[#22D3EE] bg-clip-text text-transparent"
          data-wordmark-ai=""
        >
          AI
        </span>
      </div>

      {showTagline && (
        <div
          data-tagline=""
          className={`inline-flex items-center font-sans font-normal uppercase whitespace-nowrap ${tagText} ${s.tag}`}
        >
          <span>Truth</span>
          <span className={`inline-block rounded-full bg-[#10BFA9] ${s.dot}`} aria-hidden="true" />
          <span>Trust</span>
          <span className={`inline-block rounded-full bg-[#10BFA9] ${s.dot}`} aria-hidden="true" />
          <span>Transparency</span>
        </div>
      )}
    </div>
  )
}
