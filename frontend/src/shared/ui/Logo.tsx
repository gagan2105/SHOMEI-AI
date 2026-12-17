import { ShomeiLogo } from "@/components/branding/ShomeiLogo"

/** Backward-compatible alias for the new SHOMEI AI vector brand system. */
export function Logo({ compact = false }: { compact?: boolean }) {
  return <ShomeiLogo variant={compact ? "symbol" : "navbar"} />
}
