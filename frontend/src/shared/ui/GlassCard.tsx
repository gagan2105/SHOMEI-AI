import type { HTMLAttributes, MouseEvent, ReactNode } from "react"

export interface GlassCardProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode
  spotlight?: boolean
  glow?: "none" | "emerald" | "violet" | "amber"
}

export function GlassCard({
  children,
  spotlight = true,
  glow = "none",
  className = "",
  onMouseMove,
  ...props
}: GlassCardProps) {
  const glowClasses = {
    none: "",
    emerald: "hover:border-emerald-400/35 hover:shadow-glow-emerald",
    violet: "hover:border-violet-400/35 hover:shadow-glow-violet",
    amber: "hover:border-amber-400/35 hover:shadow-glow-amber",
  }[glow]

  const handleMouseMove = (event: MouseEvent<HTMLDivElement>) => {
    if (spotlight) {
      const rect = event.currentTarget.getBoundingClientRect()
      event.currentTarget.style.setProperty("--spot-x", `${event.clientX - rect.left}px`)
      event.currentTarget.style.setProperty("--spot-y", `${event.clientY - rect.top}px`)
    }
    onMouseMove?.(event)
  }

  return (
    <div
      onMouseMove={handleMouseMove}
      className={`glass-panel rounded-2xl transition-all duration-300 ${
        spotlight ? "spotlight-card" : ""
      } ${glowClasses} ${className}`}
      {...props}
    >
      {children}
    </div>
  )
}
