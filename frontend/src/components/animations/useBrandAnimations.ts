import type { RefObject } from "react"
import { gsap, SHOMEI_EASE, useGSAP } from "@/shared/motion/gsapConfig"
import { useReducedMotion } from "@/shared/motion/useReducedMotion"

const INTRO_STORAGE_KEY = "shomei_brand_intro_seen_v1"

/** Safely check sessionStorage (never throws in restricted/private browsers). */
export function hasSeenBrandIntro(): boolean {
  try {
    return window.sessionStorage.getItem(INTRO_STORAGE_KEY) === "1"
  } catch {
    return false
  }
}

/** Safely mark intro as seen for the current browser session. */
export function markBrandIntroSeen(): void {
  try {
    window.sessionStorage.setItem(INTRO_STORAGE_KEY, "1")
  } catch {
    // ignore quota or privacy storage blocks
  }
}

/** Prepare an SVG path/shape for stroke-dasharray draw animation. */
export function prepareStrokeDraw(el: SVGGeometryElement): number {
  const length = el.getTotalLength()
  gsap.set(el, {
    strokeDasharray: length,
    strokeDashoffset: length,
  })
  return length
}

interface UseHeaderEntranceOptions {
  ready: boolean
}

/**
 * Restrained GSAP entrance for the persistent website header:
 * 1. Symbol fades and scales into place
 * 2. Wordmark reveals with subtle horizontal stagger
 * 3. Navigation fades in
 * 4. Primary CTA enters last
 */
export function useHeaderEntrance(
  headerRef: RefObject<HTMLElement | null>,
  { ready }: UseHeaderEntranceOptions,
) {
  const reduced = useReducedMotion()

  useGSAP(
    () => {
      const root = headerRef.current
      if (!root) return
      if (reduced) {
        gsap.set(root.querySelectorAll("[data-hdr]"), { autoAlpha: 1, x: 0, y: 0, scale: 1 })
        return
      }
      if (!ready) {
        gsap.set(root.querySelectorAll("[data-hdr]"), { autoAlpha: 0 })
        return
      }

      const tl = gsap.timeline({ defaults: { ease: SHOMEI_EASE.snappy } })
      tl.fromTo(
        "[data-hdr='symbol']",
        { autoAlpha: 0, scale: 0.9, y: -4 },
        { autoAlpha: 1, scale: 1, y: 0, duration: 0.55, clearProps: "transform" },
      )
        .fromTo(
          "[data-hdr='wordmark']",
          { autoAlpha: 0, x: -8 },
          { autoAlpha: 1, x: 0, duration: 0.48, clearProps: "transform" },
          "-=0.35",
        )
        .fromTo(
          "[data-hdr='nav']",
          { autoAlpha: 0, y: -6 },
          { autoAlpha: 1, y: 0, duration: 0.42, stagger: 0.06, clearProps: "transform" },
          "-=0.28",
        )
        .fromTo(
          "[data-hdr='cta']",
          { autoAlpha: 0, y: -6, scale: 0.96 },
          { autoAlpha: 1, y: 0, scale: 1, duration: 0.42, stagger: 0.07, clearProps: "transform" },
          "-=0.22",
        )
    },
    { scope: headerRef, dependencies: [ready, reduced] },
  )
}
