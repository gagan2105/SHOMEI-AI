import { useEffect, useRef, useState } from "react"
import * as THREE from "three"
import { useReducedMotion } from "@/shared/motion/useReducedMotion"

interface EvidenceCoreSceneProps {
  className?: string
  align?: "center" | "right"
  intensity?: number
}

export function EvidenceCoreScene({
  className = "",
  align = "right",
  intensity = 1,
}: EvidenceCoreSceneProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const reducedMotion = useReducedMotion()
  const [webglFailed, setWebglFailed] = useState(false)

  useEffect(() => {
    const container = containerRef.current
    if (!container) return

    let renderer: THREE.WebGLRenderer
    try {
      renderer = new THREE.WebGLRenderer({
        antialias: true,
        alpha: true,
        powerPreference: "high-performance",
      })
    } catch {
      setWebglFailed(true)
      return
    }

    const width = container.clientWidth || 800
    const height = container.clientHeight || 600
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
    renderer.setSize(width, height)
    renderer.setClearColor(0x000000, 0)
    renderer.toneMapping = THREE.ACESFilmicToneMapping
    renderer.toneMappingExposure = 1.15
    container.appendChild(renderer.domElement)

    const scene = new THREE.Scene()
    const camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 100)
    camera.position.set(0, 0.25, 8.6)

    // Lighting — emerald + violet + subtle amber rim
    const ambient = new THREE.AmbientLight(0x94a3b8, 0.55)
    scene.add(ambient)

    const keyEmerald = new THREE.PointLight(0x10b981, 26 * intensity, 22, 1.5)
    keyEmerald.position.set(4.5, 3.2, 4.5)
    scene.add(keyEmerald)

    const fillViolet = new THREE.PointLight(0x8b7cf6, 24 * intensity, 22, 1.5)
    fillViolet.position.set(-4.5, -2.5, 4.0)
    scene.add(fillViolet)

    const rimAmber = new THREE.PointLight(0xf59e0b, 12 * intensity, 18, 1.7)
    rimAmber.position.set(0.2, 4.0, -3.5)
    scene.add(rimAmber)

    // Root assembly
    const root = new THREE.Group()
    root.position.x = align === "right" ? 1.85 : 0
    scene.add(root)

    // Track resources for clean disposal
    const geometries: THREE.BufferGeometry[] = []
    const materials: THREE.Material[] = []
    const trackGeo = <T extends THREE.BufferGeometry>(g: T): T => {
      geometries.push(g)
      return g
    }
    const trackMat = <T extends THREE.Material>(m: T): T => {
      materials.push(m)
      return m
    }

    // 1. Inner crystalline octahedron core
    const coreGeo = trackGeo(new THREE.OctahedronGeometry(1.12, 0))
    const coreMat = trackMat(
      new THREE.MeshStandardMaterial({
        color: 0x10b981,
        emissive: 0x0b3d33,
        emissiveIntensity: 0.9,
        roughness: 0.16,
        metalness: 0.78,
        transparent: true,
        opacity: 0.86,
      }),
    )
    const coreMesh = new THREE.Mesh(coreGeo, coreMat)
    root.add(coreMesh)

    // Crisp luminous wireframe edges on core
    const coreEdgesGeo = trackGeo(new THREE.EdgesGeometry(coreGeo))
    const coreEdgesMat = trackMat(
      new THREE.LineBasicMaterial({ color: 0x6ee7b7, transparent: true, opacity: 0.85 }),
    )
    coreMesh.add(new THREE.LineSegments(coreEdgesGeo, coreEdgesMat))

    // Glowing inner heart sphere
    const heartGeo = trackGeo(new THREE.SphereGeometry(0.42, 24, 24))
    const heartMat = trackMat(
      new THREE.MeshBasicMaterial({ color: 0xd1fae5, transparent: true, opacity: 0.85 }),
    )
    coreMesh.add(new THREE.Mesh(heartGeo, heartMat))

    // 2. Outer translucent geodesic ledger lattice
    const shellGeo = trackGeo(new THREE.IcosahedronGeometry(2.05, 1))
    const shellWireGeo = trackGeo(new THREE.WireframeGeometry(shellGeo))
    const shellMat = trackMat(
      new THREE.LineBasicMaterial({ color: 0x8b7cf6, transparent: true, opacity: 0.28 }),
    )
    const shellLines = new THREE.LineSegments(shellWireGeo, shellMat)
    root.add(shellLines)

    // Vertex nodes on the geodesic shell
    const shellVerts = shellGeo.attributes.position
    const seen = new Set<string>()
    const uniqueVerts: number[] = []
    for (let i = 0; i < shellVerts.count; i++) {
      const x = shellVerts.getX(i)
      const y = shellVerts.getY(i)
      const z = shellVerts.getZ(i)
      const key = `${x.toFixed(2)},${y.toFixed(2)},${z.toFixed(2)}`
      if (!seen.has(key)) {
        seen.add(key)
        uniqueVerts.push(x, y, z)
      }
    }
    const vertexPointsGeo = trackGeo(new THREE.BufferGeometry())
    vertexPointsGeo.setAttribute("position", new THREE.Float32BufferAttribute(uniqueVerts, 3))
    const vertexPointsMat = trackMat(
      new THREE.PointsMaterial({
        color: 0x6ee7b7,
        size: 0.085,
        transparent: true,
        opacity: 0.9,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      }),
    )
    shellLines.add(new THREE.Points(vertexPointsGeo, vertexPointsMat))

    // 3. Three tilted astrolabe orbital rings + verification beacons
    const ringConfigs = [
      { radius: 2.65, tube: 0.018, color: 0x10b981, rotX: 1.15, rotY: 0.28, speed: 0.34, beaconColor: 0x34d399 },
      { radius: 3.1, tube: 0.014, color: 0x8b7cf6, rotX: 0.55, rotY: -0.92, speed: -0.22, beaconColor: 0xa78bfa },
      { radius: 3.55, tube: 0.011, color: 0xf59e0b, rotX: -0.82, rotY: 0.45, speed: 0.16, beaconColor: 0xfbbf24 },
    ]
    const orbitalGroups: Array<{ group: THREE.Group; speed: number }> = []
    ringConfigs.forEach((cfg) => {
      const g = new THREE.Group()
      g.rotation.set(cfg.rotX, cfg.rotY, 0)
      const torusGeo = trackGeo(new THREE.TorusGeometry(cfg.radius, cfg.tube, 12, 120))
      const torusMat = trackMat(
        new THREE.MeshBasicMaterial({ color: cfg.color, transparent: true, opacity: 0.36 }),
      )
      g.add(new THREE.Mesh(torusGeo, torusMat))

      const beaconGeo = trackGeo(new THREE.SphereGeometry(0.085, 16, 16))
      const beaconMat = trackMat(new THREE.MeshBasicMaterial({ color: cfg.beaconColor }))
      const b1 = new THREE.Mesh(beaconGeo, beaconMat)
      b1.position.set(cfg.radius, 0, 0)
      g.add(b1)

      const haloGeo = trackGeo(new THREE.SphereGeometry(0.19, 16, 16))
      const haloMat = trackMat(
        new THREE.MeshBasicMaterial({
          color: cfg.beaconColor,
          transparent: true,
          opacity: 0.22,
          blending: THREE.AdditiveBlending,
          depthWrite: false,
        }),
      )
      b1.add(new THREE.Mesh(haloGeo, haloMat))

      const b2 = b1.clone()
      b2.position.set(-cfg.radius, 0, 0)
      g.add(b2)

      root.add(g)
      orbitalGroups.push({ group: g, speed: cfg.speed })
    })

    // 4. Floating evidence constellation around the core
    const particleCount = 260
    const particlePositions = new Float32Array(particleCount * 3)
    const particleColors = new Float32Array(particleCount * 3)
    const cEmerald = new THREE.Color(0x34d399)
    const cViolet = new THREE.Color(0xa78bfa)
    const cAmber = new THREE.Color(0xfbbf24)

    for (let i = 0; i < particleCount; i++) {
      const r = 3.2 + Math.random() * 6.5
      const theta = Math.random() * Math.PI * 2
      const phi = Math.acos(2 * Math.random() - 1)
      particlePositions[i * 3] = r * Math.sin(phi) * Math.cos(theta)
      particlePositions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta) * 0.72
      particlePositions[i * 3 + 2] = r * Math.cos(phi)

      const pick = Math.random()
      const col = pick < 0.5 ? cEmerald : pick < 0.85 ? cViolet : cAmber
      particleColors[i * 3] = col.r
      particleColors[i * 3 + 1] = col.g
      particleColors[i * 3 + 2] = col.b
    }

    const starsGeo = trackGeo(new THREE.BufferGeometry())
    starsGeo.setAttribute("position", new THREE.BufferAttribute(particlePositions, 3))
    starsGeo.setAttribute("color", new THREE.BufferAttribute(particleColors, 3))
    const starsMat = trackMat(
      new THREE.PointsMaterial({
        size: 0.055,
        vertexColors: true,
        transparent: true,
        opacity: 0.65,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      }),
    )
    const stars = new THREE.Points(starsGeo, starsMat)
    scene.add(stars)

    // Pointer parallax state
    const pointer = { x: 0, y: 0, tx: 0, ty: 0 }
    const handlePointerMove = (e: PointerEvent) => {
      const rect = container.getBoundingClientRect()
      if (!rect.width || !rect.height) return
      pointer.tx = ((e.clientX - rect.left) / rect.width - 0.5) * 2
      pointer.ty = ((e.clientY - rect.top) / rect.height - 0.5) * 2
    }
    window.addEventListener("pointermove", handlePointerMove, { passive: true })

    const handleResize = () => {
      const w = container.clientWidth
      const h = container.clientHeight
      if (!w || !h) return
      camera.aspect = w / h
      camera.updateProjectionMatrix()
      renderer.setSize(w, h)
      // Center on narrow mobile screens
      root.position.x = align === "right" && w >= 960 ? 1.85 : 0
    }
    const resizeObserver = new ResizeObserver(handleResize)
    resizeObserver.observe(container)
    handleResize()

    // Initial static render
    renderer.render(scene, camera)

    let rafId = 0
    let paused = false
    const clock = new THREE.Clock()

    const handleVisibility = () => {
      paused = document.hidden
    }
    document.addEventListener("visibilitychange", handleVisibility)

    const animate = () => {
      rafId = requestAnimationFrame(animate)
      if (paused) return

      const t = clock.getElapsedTime()
      pointer.x += (pointer.tx - pointer.x) * 0.05
      pointer.y += (pointer.ty - pointer.y) * 0.05

      coreMesh.rotation.y = t * 0.35 + pointer.x * 0.45
      coreMesh.rotation.x = Math.sin(t * 0.45) * 0.18 + pointer.y * 0.25
      coreMesh.position.y = Math.sin(t * 1.1) * 0.12

      shellLines.rotation.y = -t * 0.11 + pointer.x * 0.18
      shellLines.rotation.x = t * 0.07 + pointer.y * 0.12

      orbitalGroups.forEach(({ group, speed }) => {
        group.rotation.z += speed * 0.012
      })

      stars.rotation.y = t * 0.025
      camera.position.x = pointer.x * 0.42
      camera.position.y = 0.25 - pointer.y * 0.28
      camera.lookAt(align === "right" && (container.clientWidth || 0) >= 960 ? 1.1 : 0, 0, 0)

      renderer.render(scene, camera)
    }

    if (!reducedMotion) {
      rafId = requestAnimationFrame(animate)
    }

    return () => {
      cancelAnimationFrame(rafId)
      window.removeEventListener("pointermove", handlePointerMove)
      document.removeEventListener("visibilitychange", handleVisibility)
      resizeObserver.disconnect()
      geometries.forEach((g) => g.dispose())
      materials.forEach((m) => m.dispose())
      renderer.dispose()
      if (renderer.domElement.parentNode === container) {
        container.removeChild(renderer.domElement)
      }
    }
  }, [align, intensity, reducedMotion])

  if (webglFailed) {
    return (
      <div
        className={`pointer-events-none ${className}`}
        style={{
          background:
            "radial-gradient(circle at 68% 44%, rgba(16,185,129,0.25), rgba(139,124,246,0.16) 35%, transparent 65%)",
        }}
      />
    )
  }

  return <div ref={containerRef} className={`pointer-events-none h-full w-full ${className}`} />
}
