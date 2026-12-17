import { useEffect, useRef, useState } from "react"
import * as THREE from "three"
import { Pause, Play, RotateCcw } from "lucide-react"
import {
  EVIDENCE_EDGES,
  EVIDENCE_NODES,
  type EvidenceNodeData,
} from "@/data/previewData"
import { useReducedMotion } from "@/shared/motion/useReducedMotion"

interface EvidenceGraph3DProps {
  selectedId: string | null
  onSelect: (node: EvidenceNodeData) => void
  height?: number
  className?: string
}

interface ProjectedLabel {
  id: string
  shortLabel: string
  x: number
  y: number
  visible: boolean
  status: EvidenceNodeData["status"]
}

const STATUS_COLOR: Record<EvidenceNodeData["status"], number> = {
  verified: 0x10b981,
  partial: 0x38bdf8,
  contradiction: 0xf59e0b,
  pending: 0x8b7cf6,
}

const EDGE_COLOR: Record<(typeof EVIDENCE_EDGES)[number]["relation"], number> = {
  matches: 0x10b981,
  conflicts: 0xf59e0b,
  analyzes: 0x8b7cf6,
  anchors: 0x34d399,
}

export function EvidenceGraph3D({
  selectedId,
  onSelect,
  height = 420,
  className = "",
}: EvidenceGraph3DProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const labelRefs = useRef<Record<string, HTMLButtonElement | null>>({})
  const selectedIdRef = useRef<string | null>(selectedId)
  const onSelectRef = useRef(onSelect)
  const pausedRef = useRef(false)
  const reducedMotion = useReducedMotion()
  const [isPaused, setIsPaused] = useState(false)
  const [hoveredNode, setHoveredNode] = useState<{ node: EvidenceNodeData; x: number; y: number } | null>(null)
  const [webglFailed, setWebglFailed] = useState(false)
  const resetViewRef = useRef<(() => void) | null>(null)

  useEffect(() => {
    selectedIdRef.current = selectedId
  }, [selectedId])

  useEffect(() => {
    onSelectRef.current = onSelect
  }, [onSelect])

  useEffect(() => {
    pausedRef.current = isPaused
  }, [isPaused])

  useEffect(() => {
    const container = containerRef.current
    if (!container) return

    let renderer: THREE.WebGLRenderer
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" })
    } catch {
      setWebglFailed(true)
      return
    }

    const width = container.clientWidth || 720
    const viewHeight = container.clientHeight || height
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
    renderer.setSize(width, viewHeight)
    renderer.setClearColor(0x000000, 0)
    container.appendChild(renderer.domElement)

    const scene = new THREE.Scene()
    const camera = new THREE.PerspectiveCamera(42, width / viewHeight, 0.1, 100)

    const spherical = { theta: 0.25, phi: 1.32, radius: 9.2, targetTheta: 0.25, targetPhi: 1.32, targetRadius: 9.2 }
    resetViewRef.current = () => {
      spherical.targetTheta = 0.25
      spherical.targetPhi = 1.32
      spherical.targetRadius = 9.2
    }

    // Lighting
    scene.add(new THREE.AmbientLight(0xcbd5e1, 0.65))
    const l1 = new THREE.PointLight(0x10b981, 28, 25, 1.4)
    l1.position.set(5, 4, 5)
    scene.add(l1)
    const l2 = new THREE.PointLight(0x8b7cf6, 26, 25, 1.4)
    l2.position.set(-5, -2, 4)
    scene.add(l2)
    const l3 = new THREE.PointLight(0xf59e0b, 14, 20, 1.6)
    l3.position.set(1, 4, -4)
    scene.add(l3)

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

    // Subtle floor reference grid
    const gridHelper = new THREE.GridHelper(12, 16, 0x1e293b, 0x141c29)
    gridHelper.position.y = -2.45
    const gridMats = Array.isArray(gridHelper.material) ? gridHelper.material : [gridHelper.material]
    gridMats.forEach((m) => {
      m.transparent = true
      m.opacity = 0.45
    })
    scene.add(gridHelper)

    const graphGroup = new THREE.Group()
    scene.add(graphGroup)

    const nodeMeshes: THREE.Mesh[] = []
    const nodeGroups = new Map<string, { group: THREE.Group; mesh: THREE.Mesh; ring: THREE.Mesh; data: EvidenceNodeData }>()
    const nodePos = new Map<string, THREE.Vector3>()

    EVIDENCE_NODES.forEach((node) => {
      const color = STATUS_COLOR[node.status]
      const g = new THREE.Group()
      const pos = new THREE.Vector3(...node.position)
      g.position.copy(pos)
      nodePos.set(node.id, pos)

      let geo: THREE.BufferGeometry
      switch (node.category) {
        case "document":
          geo = trackGeo(new THREE.BoxGeometry(0.56, 0.72, 0.16))
          break
        case "ledger":
          geo = trackGeo(new THREE.CylinderGeometry(0.36, 0.36, 0.24, 24))
          break
        case "firewall":
          geo = trackGeo(new THREE.OctahedronGeometry(0.46, 0))
          break
        case "agent":
          geo = trackGeo(new THREE.DodecahedronGeometry(0.44, 0))
          break
        case "chain":
          geo = trackGeo(new THREE.IcosahedronGeometry(0.44, 0))
          break
      }

      const mat = trackMat(
        new THREE.MeshStandardMaterial({
          color,
          emissive: color,
          emissiveIntensity: 0.42,
          metalness: 0.6,
          roughness: 0.22,
          transparent: true,
          opacity: 0.92,
        }),
      )
      const mesh = new THREE.Mesh(geo, mat)
      mesh.userData = { nodeId: node.id, nodeData: node }
      g.add(mesh)
      nodeMeshes.push(mesh)

      // Wireframe contour for crisp technical feel
      const edges = trackGeo(new THREE.EdgesGeometry(geo))
      const edgeMat = trackMat(new THREE.LineBasicMaterial({ color: 0xf8fafc, transparent: true, opacity: 0.45 }))
      mesh.add(new THREE.LineSegments(edges, edgeMat))

      // Halo / selection ring
      const ringGeo = trackGeo(new THREE.TorusGeometry(0.62, 0.022, 10, 48))
      const ringMat = trackMat(
        new THREE.MeshBasicMaterial({
          color,
          transparent: true,
          opacity: node.category === "firewall" ? 0.78 : 0.22,
        }),
      )
      const ring = new THREE.Mesh(ringGeo, ringMat)
      ring.rotation.x = Math.PI / 2
      g.add(ring)

      graphGroup.add(g)
      nodeGroups.set(node.id, { group: g, mesh, ring, data: node })
    })

    // Curved edges + traveling light packets
    const packets: Array<{ mesh: THREE.Mesh; curve: THREE.QuadraticBezierCurve3; speed: number; offset: number }> = []
    EVIDENCE_EDGES.forEach((edge, idx) => {
      const start = nodePos.get(edge.from)
      const end = nodePos.get(edge.to)
      if (!start || !end) return

      const mid = start.clone().add(end).multiplyScalar(0.5)
      mid.y += (idx % 2 === 0 ? 0.45 : -0.35)
      const curve = new THREE.QuadraticBezierCurve3(start, mid, end)

      const tubeGeo = trackGeo(new THREE.TubeGeometry(curve, 28, 0.02, 6, false))
      const edgeCol = EDGE_COLOR[edge.relation]
      const tubeMat = trackMat(
        new THREE.MeshBasicMaterial({ color: edgeCol, transparent: true, opacity: 0.4 }),
      )
      graphGroup.add(new THREE.Mesh(tubeGeo, tubeMat))

      // Traveling signal sphere
      const packetGeo = trackGeo(new THREE.SphereGeometry(0.065, 10, 10))
      const packetMat = trackMat(new THREE.MeshBasicMaterial({ color: edgeCol }))
      const packetMesh = new THREE.Mesh(packetGeo, packetMat)
      graphGroup.add(packetMesh)
      packets.push({
        mesh: packetMesh,
        curve,
        speed: 0.22 + (idx % 3) * 0.07,
        offset: idx * 0.19,
      })
    })

    // Drag / orbit + hover raycasting
    const raycaster = new THREE.Raycaster()
    const mouse = new THREE.Vector2(-99, -99)
    let isDragging = false
    let dragMoved = false
    let lastX = 0
    let lastY = 0
    let hoveredId: string | null = null

    const onPointerDown = (e: PointerEvent) => {
      isDragging = true
      dragMoved = false
      lastX = e.clientX
      lastY = e.clientY
    }

    const onPointerMove = (e: PointerEvent) => {
      const rect = container.getBoundingClientRect()
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1

      if (isDragging) {
        const dx = e.clientX - lastX
        const dy = e.clientY - lastY
        if (Math.abs(dx) + Math.abs(dy) > 3) dragMoved = true
        spherical.targetTheta -= dx * 0.008
        spherical.targetPhi = Math.max(0.45, Math.min(2.4, spherical.targetPhi - dy * 0.008))
        lastX = e.clientX
        lastY = e.clientY
        return
      }

      raycaster.setFromCamera(mouse, camera)
      const hits = raycaster.intersectObjects(nodeMeshes, false)
      if (hits.length > 0) {
        const node = hits[0].object.userData.nodeData as EvidenceNodeData
        hoveredId = node.id
        container.style.cursor = "pointer"
        setHoveredNode({
          node,
          x: e.clientX - rect.left,
          y: e.clientY - rect.top,
        })
      } else {
        hoveredId = null
        container.style.cursor = "grab"
        setHoveredNode(null)
      }
    }

    const onPointerUp = () => {
      if (isDragging && !dragMoved) {
        raycaster.setFromCamera(mouse, camera)
        const hits = raycaster.intersectObjects(nodeMeshes, false)
        if (hits.length > 0) {
          const node = hits[0].object.userData.nodeData as EvidenceNodeData
          onSelectRef.current(node)
        }
      }
      isDragging = false
    }

    const onPointerLeave = () => {
      isDragging = false
      hoveredId = null
      setHoveredNode(null)
    }

    const onWheel = (e: WheelEvent) => {
      e.preventDefault()
      spherical.targetRadius = Math.max(5.8, Math.min(13.5, spherical.targetRadius + e.deltaY * 0.004))
    }

    const dom = renderer.domElement
    dom.addEventListener("pointerdown", onPointerDown)
    dom.addEventListener("pointermove", onPointerMove)
    dom.addEventListener("pointerup", onPointerUp)
    dom.addEventListener("pointerleave", onPointerLeave)
    dom.addEventListener("wheel", onWheel, { passive: false })

    const handleResize = () => {
      const w = container.clientWidth
      const h = container.clientHeight
      if (!w || !h) return
      camera.aspect = w / h
      camera.updateProjectionMatrix()
      renderer.setSize(w, h)
    }
    const resizeObserver = new ResizeObserver(handleResize)
    resizeObserver.observe(container)

    const projVec = new THREE.Vector3()
    const updateLabels = () => {
      const w = container.clientWidth
      const h = container.clientHeight
      EVIDENCE_NODES.forEach((node) => {
        const entry = nodeGroups.get(node.id)
        const el = labelRefs.current[node.id]
        if (!entry || !el) return
        projVec.copy(entry.group.position)
        projVec.y -= 0.62
        projVec.project(camera)
        const x = (projVec.x * 0.5 + 0.5) * w
        const y = (-projVec.y * 0.5 + 0.5) * h
        const visible = projVec.z < 1 && x > -20 && x < w + 20 && y > -20 && y < h + 20
        el.style.transform = `translate(-50%, -50%) translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0)`
        el.style.opacity = visible ? (selectedIdRef.current === node.id || hoveredId === node.id ? "1" : "0.78") : "0"
      })
    }

    const clock = new THREE.Clock()
    let rafId = 0
    let tabHidden = false
    const onVisibility = () => {
      tabHidden = document.hidden
    }
    document.addEventListener("visibilitychange", onVisibility)

    const renderFrame = (t: number) => {
      if (!pausedRef.current && !reducedMotion && !isDragging) {
        spherical.targetTheta += 0.0018
      }
      spherical.theta += (spherical.targetTheta - spherical.theta) * 0.08
      spherical.phi += (spherical.targetPhi - spherical.phi) * 0.08
      spherical.radius += (spherical.targetRadius - spherical.radius) * 0.08

      camera.position.setFromSphericalCoords(spherical.radius, spherical.phi, spherical.theta)
      camera.lookAt(0, 0.05, 0)

      nodeGroups.forEach(({ group, mesh, ring, data }, id) => {
        const active = selectedIdRef.current === id || hoveredId === id
        const baseY = data.position[1]
        if (!reducedMotion && !pausedRef.current) {
          group.position.y = baseY + Math.sin(t * 1.15 + data.position[0]) * 0.08
          mesh.rotation.y = t * (data.category === "firewall" ? 0.65 : 0.35)
          if (data.category === "firewall") {
            ring.rotation.z = t * 0.9
            ring.rotation.x = Math.PI / 2 + Math.sin(t * 1.3) * 0.25
          }
        }
        const targetScale = active ? 1.24 : 1.0
        mesh.scale.lerp(new THREE.Vector3(targetScale, targetScale, targetScale), 0.14)
        const rMat = ring.material as THREE.MeshBasicMaterial
        rMat.opacity = active ? 0.95 : data.category === "firewall" ? 0.65 : 0.2
      })

      packets.forEach(({ mesh, curve, speed, offset }) => {
        const progress = reducedMotion ? 0.5 : (t * speed + offset) % 1
        mesh.position.copy(curve.getPointAt(progress))
      })

      renderer.render(scene, camera)
      updateLabels()
    }

    renderFrame(0)

    const animate = () => {
      rafId = requestAnimationFrame(animate)
      if (tabHidden) return
      renderFrame(clock.getElapsedTime())
    }
    rafId = requestAnimationFrame(animate)

    return () => {
      cancelAnimationFrame(rafId)
      document.removeEventListener("visibilitychange", onVisibility)
      dom.removeEventListener("pointerdown", onPointerDown)
      dom.removeEventListener("pointermove", onPointerMove)
      dom.removeEventListener("pointerup", onPointerUp)
      dom.removeEventListener("pointerleave", onPointerLeave)
      dom.removeEventListener("wheel", onWheel)
      resizeObserver.disconnect()
      geometries.forEach((g) => g.dispose())
      materials.forEach((m) => m.dispose())
      gridMats.forEach((m) => m.dispose())
      gridHelper.geometry.dispose()
      renderer.dispose()
      if (dom.parentNode === container) container.removeChild(dom)
    }
  }, [height, reducedMotion])

  const labelToneClass: Record<ProjectedLabel["status"], string> = {
    verified: "border-emerald-400/35 text-emerald-200",
    partial: "border-sky-400/35 text-sky-200",
    contradiction: "border-amber-400/45 text-amber-200",
    pending: "border-violet-400/35 text-violet-200",
  }

  if (webglFailed) {
    return (
      <div className={`flex items-center justify-center rounded-xl border border-slate-700/50 bg-slate-900/60 p-6 text-sm text-slate-400 ${className}`} style={{ height }}>
        WebGL is unavailable in this browser. Select an evidence node below to inspect it.
      </div>
    )
  }

  return (
    <div
      className={`relative w-full overflow-hidden rounded-xl bg-[radial-gradient(circle_at_50%_40%,rgba(16,185,129,0.08),rgba(139,124,246,0.05)_40%,transparent_75%)] ${className}`}
      style={{ height }}
    >
      <div ref={containerRef} className="h-full w-full touch-none" />

      {/* Crisp projected HTML node labels */}
      <div className="pointer-events-none absolute inset-0 overflow-hidden">
        {EVIDENCE_NODES.map((node) => {
          const isSelected = selectedId === node.id
          return (
            <button
              key={node.id}
              ref={(el) => {
                labelRefs.current[node.id] = el
              }}
              type="button"
              onClick={() => onSelect(node)}
              className={`pointer-events-auto absolute left-0 top-0 whitespace-nowrap rounded-md border px-2 py-0.5 font-mono text-[10px] font-medium tracking-wider backdrop-blur-md transition-colors ${
                isSelected
                  ? "bg-emerald-500/20 border-emerald-300 text-white shadow-glow-emerald"
                  : `bg-[#0C121C]/80 ${labelToneClass[node.status]} hover:bg-slate-800/90`
              }`}
            >
              {node.shortLabel}
            </button>
          )
        })}
      </div>

      {/* Hover Tooltip */}
      {hoveredNode && (
        <div
          className="pointer-events-none absolute z-20 w-56 rounded-xl border border-white/10 bg-[#0B111B]/95 p-3 shadow-2xl backdrop-blur-md"
          style={{
            left: Math.min(Math.max(hoveredNode.x + 14, 12), 460),
            top: Math.max(hoveredNode.y - 76, 12),
          }}
        >
          <div className="text-xs font-semibold text-slate-100">{hoveredNode.node.label}</div>
          {hoveredNode.node.amount && (
            <div className="mt-1 font-mono text-xs text-emerald-300">{hoveredNode.node.amount}</div>
          )}
          <div className="mt-1 font-mono text-[10px] text-slate-400">
            Conf {(hoveredNode.node.confidence * 100).toFixed(0)}% · Click to inspect
          </div>
        </div>
      )}

      {/* Controls */}
      <div className="absolute bottom-3 left-3 flex items-center gap-2">
        <div className="hidden sm:flex items-center gap-3 rounded-lg border border-white/[0.08] bg-[#0B111B]/80 px-2.5 py-1.5 text-[10px] text-slate-400 backdrop-blur-md">
          <span className="inline-flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-emerald-400" />Verified</span>
          <span className="inline-flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-amber-400" />Firewall</span>
          <span className="inline-flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-violet-400" />Agent</span>
        </div>
      </div>

      <div className="absolute bottom-3 right-3 flex items-center gap-1.5">
        <button
          type="button"
          onClick={() => setIsPaused((p) => !p)}
          title={isPaused ? "Resume motion" : "Pause motion"}
          className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 bg-[#0B111B]/80 text-slate-300 backdrop-blur-md transition hover:border-emerald-400/40 hover:text-white"
        >
          {isPaused ? <Play className="h-3.5 w-3.5" /> : <Pause className="h-3.5 w-3.5" />}
        </button>
        <button
          type="button"
          onClick={() => resetViewRef.current?.()}
          title="Reset camera"
          className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 bg-[#0B111B]/80 text-slate-300 backdrop-blur-md transition hover:border-emerald-400/40 hover:text-white"
        >
          <RotateCcw className="h-3.5 w-3.5" />
        </button>
      </div>
    </div>
  )
}
