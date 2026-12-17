import { useMemo, useRef, useState } from "react"
import { Link, useLocation, useNavigate } from "react-router-dom"
import {
  Blocks,
  Bot,
  Cpu,
  FileText,
  LayoutDashboard,
  LogIn,
  LogOut,
  Menu,
  Scale,
  ShieldAlert,
  Sparkles,
  X,
} from "lucide-react"
import { useAuthStore } from "@/core/authStore"
import { Logo } from "@/shared/ui/Logo"
import { Badge } from "@/shared/ui/Badge"
import { Button } from "@/shared/ui/Button"
import { gsap, SHOMEI_EASE, useGSAP } from "@/shared/motion/gsapConfig"
import { useReducedMotion } from "@/shared/motion/useReducedMotion"
import OverviewView from "@/app/dashboard/views/OverviewView"
import DocumentsView from "@/app/dashboard/views/DocumentsView"
import ReconciliationView from "@/app/dashboard/views/ReconciliationView"
import InvestigationView from "@/app/dashboard/views/InvestigationView"
import BlockchainView from "@/app/dashboard/views/BlockchainView"
import SlmView from "@/app/dashboard/views/SlmView"

interface NavItem {
  path: string
  label: string
  icon: typeof LayoutDashboard
  badge?: string
  badgeTone?: "emerald" | "violet" | "amber"
}

const NAV_ITEMS: NavItem[] = [
  { path: "/dashboard", label: "Command Center", icon: LayoutDashboard },
  { path: "/documents", label: "Documents", icon: FileText, badge: "SHA-256", badgeTone: "emerald" },
  { path: "/reconciliation", label: "Reconciliation", icon: Scale },
  { path: "/investigation", label: "Investigation", icon: Bot, badge: "1 Flag", badgeTone: "amber" },
  { path: "/blockchain", label: "Blockchain Audit", icon: Blocks },
  { path: "/slm", label: "SLM Lab", icon: Cpu, badge: "LoRA", badgeTone: "violet" },
]

const PAGE_META: Record<string, { title: string; subtitle: string }> = {
  "/dashboard": {
    title: "Command Center",
    subtitle: "3D evidence network, reconciliation telemetry, and active LangGraph investigation state",
  },
  "/documents": {
    title: "Document Intelligence",
    subtitle: "Compute real SHA-256 hashes client-side and inspect OCR + SLM extraction provenance",
  },
  "/reconciliation": {
    title: "Reconciliation Workspace",
    subtitle: "Deterministic multi-document comparison with live tolerance recalculation",
  },
  "/investigation": {
    title: "Investigation Center",
    subtitle: "Interactive 3D graph, Contradiction Firewall snapshot, and human approval gate",
  },
  "/blockchain": {
    title: "Blockchain Integrity",
    subtitle: "Verify SHA-256 digests against recorded hashes — independent of AI conclusions",
  },
  "/slm": {
    title: "SLM Fine-Tuning Lab",
    subtitle: "Compare deterministic regex, Gemini API teacher, and domain-adapted Phi-3 Mini LoRA targets",
  },
}

export default function DashboardShell() {
  const location = useLocation()
  const navigate = useNavigate()
  const [mobileOpen, setMobileOpen] = useState(false)
  const contentRef = useRef<HTMLDivElement>(null)
  const reduced = useReducedMotion()

  const user = useAuthStore((s) => s.user)
  const activeOrg = useAuthStore((s) => s.activeOrg)
  const roles = useAuthStore((s) => s.roles)
  const signOut = useAuthStore((s) => s.signOut)

  const currentPath = location.pathname === "/" ? "/dashboard" : location.pathname
  const meta = useMemo(
    () => PAGE_META[currentPath] ?? PAGE_META["/dashboard"],
    [currentPath],
  )

  useGSAP(
    () => {
      if (reduced) return
      gsap.fromTo(
        ".page-transition",
        { y: 16, opacity: 0 },
        { y: 0, opacity: 1, duration: 0.48, ease: SHOMEI_EASE.snappy, clearProps: "transform" },
      )
    },
    { scope: contentRef, dependencies: [currentPath, reduced] },
  )

  const handleSignOut = async () => {
    await signOut()
    navigate("/login")
  }

  const renderView = () => {
    switch (currentPath) {
      case "/documents":
        return <DocumentsView />
      case "/reconciliation":
        return <ReconciliationView />
      case "/investigation":
        return <InvestigationView />
      case "/blockchain":
        return <BlockchainView />
      case "/slm":
        return <SlmView />
      default:
        return <OverviewView />
    }
  }

  const sidebarContent = (
    <div className="flex h-full flex-col">
      <div className="flex h-16 items-center justify-between border-b border-white/[0.07] px-5">
        <Link to="/" onClick={() => setMobileOpen(false)}>
          <Logo />
        </Link>
        <button
          type="button"
          onClick={() => setMobileOpen(false)}
          className="rounded-lg p-1.5 text-slate-400 hover:bg-white/[0.06] hover:text-white lg:hidden"
          aria-label="Close sidebar"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <nav className="flex-1 space-y-1 p-3.5">
        <div className="px-3 pb-2 pt-1 font-mono text-[10px] uppercase tracking-[0.2em] text-slate-500">
          Workspace
        </div>
        {NAV_ITEMS.map(({ path, label, icon: Icon, badge, badgeTone }) => {
          const active = currentPath === path
          return (
            <Link
              key={path}
              to={path}
              onClick={() => setMobileOpen(false)}
              className={`group flex items-center justify-between rounded-xl px-3 py-2.5 text-sm font-medium transition-all ${
                active
                  ? "bg-gradient-to-r from-emerald-500/[0.18] to-violet-500/10 text-white border border-emerald-400/25 shadow-[inset_0_1px_0_rgba(255,255,255,0.08)]"
                  : "text-slate-400 border border-transparent hover:bg-white/[0.04] hover:text-slate-100"
              }`}
            >
              <span className="flex items-center gap-3">
                <Icon
                  className={`h-4 w-4 transition-colors ${
                    active ? "text-emerald-400" : "text-slate-500 group-hover:text-slate-300"
                  }`}
                />
                {label}
              </span>
              {badge && (
                <span
                  className={`rounded-full px-2 py-0.5 font-mono text-[9px] font-semibold ${
                    badgeTone === "emerald"
                      ? "bg-emerald-500/15 text-emerald-300"
                      : badgeTone === "amber"
                      ? "bg-amber-500/15 text-amber-300"
                      : "bg-violet-500/15 text-violet-300"
                  }`}
                >
                  {badge}
                </span>
              )}
            </Link>
          )
        })}
      </nav>

      {/* Firewall Guarantee Footer */}
      <div className="m-3.5 rounded-xl border border-amber-400/20 bg-amber-500/[0.06] p-3.5">
        <div className="flex items-center gap-2 text-xs font-semibold text-amber-300">
          <ShieldAlert className="h-4 w-4 shrink-0" />
          <span>Contradiction Firewall</span>
        </div>
        <p className="mt-1.5 text-[11px] leading-relaxed text-slate-400">
          Original claims stay preserved and visible. AI suggestions require human approval.
        </p>
      </div>

      {/* Account Block */}
      <div className="border-t border-white/[0.07] p-3.5">
        {user ? (
          <div className="flex items-center justify-between gap-2 rounded-xl bg-white/[0.03] px-3 py-2.5">
            <div className="min-w-0">
              <div className="truncate text-xs font-semibold text-white">{user.full_name}</div>
              <div className="truncate font-mono text-[10px] text-emerald-300">
                {roles[0] ?? "member"} · {activeOrg?.name ?? "No org"}
              </div>
            </div>
            <button
              type="button"
              onClick={handleSignOut}
              title="Sign out"
              className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-500/15 hover:text-rose-300"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        ) : (
          <Link to="/login">
            <Button variant="secondary" size="sm" className="w-full">
              <LogIn className="h-3.5 w-3.5" />
              Sign in to live API
            </Button>
          </Link>
        )}
      </div>
    </div>
  )

  return (
    <div className="flex min-h-screen aurora-bg">
      <div className="pointer-events-none fixed inset-0 bg-grid-slate bg-[size:56px_56px] opacity-40" />

      {/* Desktop Sidebar */}
      <aside className="relative z-30 hidden w-64 shrink-0 border-r border-white/[0.07] bg-[#0B111B]/80 backdrop-blur-xl lg:block">
        <div className="sticky top-0 h-screen">{sidebarContent}</div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-black/70 backdrop-blur-sm"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-10 w-72 max-w-[85vw] border-r border-white/10 bg-[#0B111B]">
            {sidebarContent}
          </aside>
        </div>
      )}

      {/* Main Content */}
      <div className="relative z-10 flex min-w-0 flex-1 flex-col">
        {/* Top Header */}
        <header className="sticky top-0 z-20 flex h-16 items-center justify-between gap-4 border-b border-white/[0.07] bg-[#090E16]/75 px-4 backdrop-blur-xl sm:px-6 lg:px-8">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              className="rounded-lg border border-white/10 p-2 text-slate-300 hover:bg-white/[0.06] lg:hidden"
              aria-label="Open navigation"
            >
              <Menu className="h-4 w-4" />
            </button>
            <div className="min-w-0">
              <h1 className="truncate font-display text-lg font-bold text-white">{meta.title}</h1>
              <p className="hidden truncate text-xs text-slate-400 sm:block">{meta.subtitle}</p>
            </div>
          </div>

          <div className="flex items-center gap-2.5 shrink-0">
            <Badge tone={user ? "emerald" : "violet"} pulse>
              <Sparkles className="h-3 w-3" />
              {user ? "Live Auth Session" : "Interactive Preview Data"}
            </Badge>
          </div>
        </header>

        {/* Active View */}
        <main ref={contentRef} className="flex-1 p-4 sm:p-6 lg:p-8">
          <div className="page-transition mx-auto max-w-7xl">{renderView()}</div>
        </main>
      </div>
    </div>
  )
}
