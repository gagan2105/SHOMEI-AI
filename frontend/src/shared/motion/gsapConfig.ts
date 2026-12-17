import gsap from "gsap"
import { ScrollTrigger } from "gsap/ScrollTrigger"
import { useGSAP } from "@gsap/react"

gsap.registerPlugin(ScrollTrigger, useGSAP)

export const SHOMEI_EASE = {
  snappy: "power3.out",
  cinematic: "expo.out",
  smooth: "power2.inOut",
  spring: "back.out(1.4)",
} as const

export { gsap, ScrollTrigger, useGSAP }
