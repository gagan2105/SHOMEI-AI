import { useRef } from "react"
import { gsap, SHOMEI_EASE, useGSAP } from "@/shared/motion/gsapConfig"
import { useReducedMotion } from "@/shared/motion/useReducedMotion"

interface AnimatedCounterProps {
  value: number
  decimals?: number
  prefix?: string
  suffix?: string
  duration?: number
  className?: string
}

export function AnimatedCounter({
  value,
  decimals = 0,
  prefix = "",
  suffix = "",
  duration = 1.25,
  className = "",
}: AnimatedCounterProps) {
  const ref = useRef<HTMLSpanElement>(null)
  const reduced = useReducedMotion()

  const format = (num: number) =>
    `${prefix}${num.toLocaleString("en-IN", {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    })}${suffix}`

  useGSAP(
    () => {
      const el = ref.current
      if (!el) return
      if (reduced) {
        el.textContent = format(value)
        return
      }
      const tracker = { val: 0 }
      gsap.to(tracker, {
        val: value,
        duration,
        ease: SHOMEI_EASE.cinematic,
        onUpdate: () => {
          el.textContent = format(tracker.val)
        },
      })
    },
    { dependencies: [value, decimals, prefix, suffix, reduced], scope: ref },
  )

  return (
    <span ref={ref} className={`tabular-nums ${className}`}>
      {format(value)}
    </span>
  )
}
