import { useEffect, useRef } from "react"
import { ShomeiSymbol } from "@/components/branding/ShomeiSymbol"
import { ShomeiWordmark } from "@/components/branding/ShomeiWordmark"
import { gsap, SHOMEI_EASE, useGSAP } from "@/shared/motion/gsapConfig"
import { useReducedMotion } from "@/shared/motion/useReducedMotion"
import { markBrandIntroSeen, prepareStrokeDraw } from "@/components/animations/useBrandAnimations"

interface BrandIntroProps {
  /** Called right as the overlay begins dissolving into the hero (prevents visual pause) */
  onRevealStart?: () => void
  /** Called once the intro has finished or been skipped */
  onComplete: () => void
}

/**
 * Cinematic ~3.6s first-visit SHOMEI AI brand introduction:
 * Scene 1 — Deep navy canvas + Enso brush-circle stroke reveal
 * Scene 2 — Japanese kanji 証 + sakura blossom + teal/cyan waves
 * Scene 3 — Vertical divider + SHOMEI AI wordmark + tagline stagger
 * Scene 4 — Seamless dissolve into the landing-page hero
 */
export function BrandIntro({ onRevealStart, onComplete }: BrandIntroProps) {
  const overlayRef = useRef<HTMLDivElement>(null)
  const timelineRef = useRef<gsap.core.Timeline | null>(null)
  const finishedRef = useRef(false)
  const reduced = useReducedMotion()

  const finishImmediately = () => {
    if (finishedRef.current) return
    finishedRef.current = true
    timelineRef.current?.kill()
    markBrandIntroSeen()
    onRevealStart?.()
    onComplete()
  }

  // Respect prefers-reduced-motion: skip cinematic overlay entirely
  useEffect(() => {
    if (reduced) {
      finishImmediately()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [reduced])

  // Lock page scroll only while intro overlay is active
  useEffect(() => {
    if (reduced) return
    const prevOverflow = document.body.style.overflow
    document.body.style.overflow = "hidden"

    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") finishImmediately()
    }
    window.addEventListener("keydown", onKeyDown)

    return () => {
      document.body.style.overflow = prevOverflow
      window.removeEventListener("keydown", onKeyDown)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [reduced])

  useGSAP(
    () => {
      const root = overlayRef.current
      if (!root || reduced || finishedRef.current) return

      const ensoDrawPaths = root.querySelectorAll<SVGGeometryElement>("[data-enso-draw]")
      const ensoBodyPaths = root.querySelectorAll<SVGElement>("[data-enso-body]")
      const kanji = root.querySelector<SVGElement>("[data-kanji]")
      const sakura = root.querySelector<SVGElement>("[data-sakura]")
      const waveStrokes = root.querySelectorAll<SVGGeometryElement>("[data-wave-stroke]")
      const waveFills = root.querySelectorAll<SVGElement>("[data-wave]")
      const divider = root.querySelector<HTMLElement>("[data-intro-divider]")
      const letters = root.querySelectorAll<HTMLElement>("[data-wordmark-letter]")
      const aiAccent = root.querySelector<HTMLElement>("[data-wordmark-ai]")
      const tagline = root.querySelector<HTMLElement>("[data-tagline]")
      const ambient = root.querySelector<HTMLElement>("[data-intro-ambient]")
      const lockup = root.querySelector<HTMLElement>("[data-intro-lockup]")

      // Initial clean states (GPU-friendly opacity/transform/dashoffset only)
      ensoDrawPaths.forEach((p) => prepareStrokeDraw(p))
      waveStrokes.forEach((p) => prepareStrokeDraw(p))
      gsap.set(ensoBodyPaths, { autoAlpha: 0 })
      gsap.set(waveFills, { autoAlpha: 0, x: -12 })
      if (kanji) gsap.set(kanji, { autoAlpha: 0, y: 10, scale: 0.94, transformOrigin: "50% 50%" })
      if (sakura) gsap.set(sakura, { autoAlpha: 0, scale: 0.45, rotation: -22 })
      if (divider) gsap.set(divider, { scaleY: 0, autoAlpha: 0, transformOrigin: "50% 50%" })
      gsap.set(letters, { autoAlpha: 0, x: -10 })
      if (aiAccent) gsap.set(aiAccent, { autoAlpha: 0, x: -8 })
      if (tagline) gsap.set(tagline, { autoAlpha: 0, y: 8 })
      if (ambient) gsap.set(ambient, { autoAlpha: 0, scale: 0.9 })

      const tl = gsap.timeline({
        onComplete: () => {
          if (finishedRef.current) return
          finishedRef.current = true
          markBrandIntroSeen()
          onComplete()
        },
      })
      timelineRef.current = tl

      // SCENE 1 — Deep navy + soft light + Enso stroke reveal (0.0s – 1.05s)
      if (ambient) {
        tl.to(ambient, { autoAlpha: 1, scale: 1, duration: 0.95, ease: "power2.out" }, 0)
      }
      tl.to(
        ensoDrawPaths,
        { strokeDashoffset: 0, duration: 0.92, ease: "power2.inOut" },
        0.12,
      )
      tl.to(
        ensoBodyPaths,
        { autoAlpha: 1, duration: 0.62, stagger: 0.08, ease: "power2.out" },
        0.48,
      )
      // Fade centerline helper once tapered brush body settles
      tl.to(
        ensoDrawPaths,
        { autoAlpha: 0, duration: 0.35, ease: "power1.out" },
        0.88,
      )

      // SCENE 2 — Japanese 証, Sakura blossom, and flowing waves (0.82s – 1.92s)
      if (kanji) {
        tl.to(
          kanji,
          { autoAlpha: 1, y: 0, scale: 1, duration: 0.68, ease: SHOMEI_EASE.cinematic },
          0.82,
        )
      }
      if (sakura) {
        tl.to(
          sakura,
          { autoAlpha: 1, scale: 1, rotation: -8, duration: 0.62, ease: "back.out(1.25)" },
          1.08,
        )
      }
      tl.to(
        waveStrokes,
        { strokeDashoffset: 0, duration: 0.72, stagger: 0.12, ease: "power2.inOut" },
        1.14,
      )
      tl.to(
        waveFills,
        { autoAlpha: 1, x: 0, duration: 0.66, stagger: 0.12, ease: SHOMEI_EASE.snappy },
        1.28,
      )
      tl.to(
        waveStrokes,
        { autoAlpha: 0, duration: 0.3, ease: "power1.out" },
        1.72,
      )

      // SCENE 3 — Divider, SHOMEI wordmark, AI gradient accent, tagline (1.58s – 2.68s)
      if (divider) {
        tl.to(
          divider,
          { autoAlpha: 1, scaleY: 1, duration: 0.44, ease: SHOMEI_EASE.snappy },
          1.56,
        )
      }
      tl.to(
        letters,
        { autoAlpha: 1, x: 0, duration: 0.48, stagger: 0.045, ease: SHOMEI_EASE.snappy },
        1.68,
      )
      if (aiAccent) {
        tl.to(
          aiAccent,
          { autoAlpha: 1, x: 0, duration: 0.52, ease: SHOMEI_EASE.cinematic },
          2.02,
        )
      }
      if (tagline) {
        tl.to(
          tagline,
          { autoAlpha: 1, y: 0, duration: 0.56, ease: SHOMEI_EASE.snappy },
          2.22,
        )
      }

      // Brief poised hold so the lockup breathes cleanly (~0.35s)
      // SCENE 4 — Seamless transition into website hero (2.88s – 3.58s)
      tl.call(() => onRevealStart?.(), [], 2.86)
      if (lockup) {
        tl.to(
          lockup,
          { y: -18, scale: 0.96, autoAlpha: 0, duration: 0.52, ease: "power2.inOut" },
          2.88,
        )
      }
      tl.to(
        root,
        { autoAlpha: 0, duration: 0.62, ease: "power2.inOut" },
        2.96,
      )
    },
    { scope: overlayRef, dependencies: [reduced] },
  )

  if (reduced) return null

  return (
    <div
      ref={overlayRef}
      role="presentation"
      aria-label="SHOMEI AI introduction"
      className="fixed inset-0 z-[100] flex items-center justify-center bg-[#080F20] overflow-hidden"
    >
      {/* Restrained soft radial ambient illumination */}
      <div
        data-intro-ambient=""
        className="pointer-events-none absolute inset-0"
        style={{
          background:
            "radial-gradient(ellipse 52% 46% at 50% 48%, rgba(16,191,169,0.11), rgba(14,116,144,0.06) 42%, rgba(8,15,32,0) 72%)",
        }}
      />

      {/* Centered lockup */}
      <div
        data-intro-lockup=""
        className="relative z-10 flex flex-col items-center gap-6 px-6 sm:flex-row sm:gap-7"
      >
        <ShomeiSymbol size={104} className="sm:hidden" />
        <ShomeiSymbol size={126} className="hidden sm:block" />

        <span
          data-intro-divider=""
          className="hidden h-24 w-px bg-[#F1F5F9]/25 sm:block"
          aria-hidden="true"
        />

        <ShomeiWordmark
          size="hero"
          showTagline
          splitLetters
          className="items-center text-center sm:items-start sm:text-left"
        />
      </div>

      {/* Subtle accessible skip control */}
      <button
        type="button"
        onClick={finishImmediately}
        className="absolute bottom-7 right-7 z-20 rounded-full border border-white/10 bg-white/[0.04] px-3.5 py-1.5 font-mono text-[11px] tracking-wider text-slate-400 backdrop-blur-md transition hover:border-[#10BFA9]/40 hover:text-[#F1F5F9]"
      >
        Skip intro
      </button>
    </div>
  )
}
