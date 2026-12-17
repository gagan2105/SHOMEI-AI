import { ShomeiSymbol, type BrandTone } from "@/components/branding/ShomeiSymbol"
import { ShomeiWordmark } from "@/components/branding/ShomeiWordmark"

export type ShomeiLogoVariant = "full" | "symbol" | "navbar" | "footer" | "mobile"

export interface ShomeiLogoProps {
  variant?: ShomeiLogoVariant
  tone?: BrandTone
  className?: string
}

/**
 * Unified SHOMEI AI vector brand lockup supporting all required variants:
 * - full: horizontal lockup with hairline divider + wordmark + tagline
 * - navbar: refined compact horizontal navbar logo
 * - symbol: emblem only (collapsed sidebar, mobile marks)
 * - footer: understated horizontal lockup with tagline
 * - mobile: compact symbol + wordmark without tagline
 */
export function ShomeiLogo({
  variant = "navbar",
  tone = "dark",
  className = "",
}: ShomeiLogoProps) {
  const dividerClass = tone === "dark" ? "bg-[#F1F5F9]/25" : "bg-[#080F20]/20"

  if (variant === "symbol") {
    return (
      <span
        className={`group inline-flex items-center justify-center transition-transform duration-300 hover:scale-[1.04] ${className}`}
      >
        <ShomeiSymbol size={36} tone={tone} title="SHOMEI AI" />
      </span>
    )
  }

  if (variant === "mobile") {
    return (
      <span
        className={`group inline-flex items-center gap-2 transition-opacity duration-200 hover:opacity-95 ${className}`}
      >
        <ShomeiSymbol size={30} tone={tone} className="transition-transform duration-300 group-hover:scale-[1.04]" />
        <ShomeiWordmark tone={tone} size="sm" showTagline={false} />
      </span>
    )
  }

  if (variant === "navbar") {
    return (
      <span
        className={`group inline-flex items-center gap-2.5 transition-opacity duration-200 hover:opacity-95 ${className}`}
      >
        <ShomeiSymbol
          size={36}
          tone={tone}
          className="transition-transform duration-300 ease-out group-hover:scale-[1.04]"
        />
        <span
          className={`h-7 w-px shrink-0 ${dividerClass}`}
          aria-hidden="true"
          data-brand-divider=""
        />
        <ShomeiWordmark tone={tone} size="md" showTagline={false} />
      </span>
    )
  }

  if (variant === "footer") {
    return (
      <span
        className={`group inline-flex items-center gap-3.5 transition-opacity duration-200 hover:opacity-95 ${className}`}
      >
        <ShomeiSymbol
          size={44}
          tone={tone}
          className="transition-transform duration-300 group-hover:scale-[1.03]"
        />
        <span
          className={`h-9 w-px shrink-0 ${dividerClass}`}
          aria-hidden="true"
          data-brand-divider=""
        />
        <ShomeiWordmark tone={tone} size="md" showTagline />
      </span>
    )
  }

  // "full" horizontal lockup
  return (
    <span
      className={`group inline-flex items-center gap-4 sm:gap-5 ${className}`}
    >
      <ShomeiSymbol
        size={56}
        tone={tone}
        className="transition-transform duration-300 ease-out group-hover:scale-[1.03]"
      />
      <span
        className={`h-12 w-px shrink-0 ${dividerClass}`}
        aria-hidden="true"
        data-brand-divider=""
      />
      <ShomeiWordmark tone={tone} size="lg" showTagline />
    </span>
  )
}
