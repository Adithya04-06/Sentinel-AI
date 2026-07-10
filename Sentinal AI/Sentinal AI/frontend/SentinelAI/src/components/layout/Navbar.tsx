import { useState, useRef, useEffect } from 'react'
import { useLocation } from 'react-router-dom'
import {
  Menu,
  Bell,
  Search,
  PanelLeft,
  ChevronDown,
  Settings,
  LogOut,
  User,
  X,
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'

// ── Route metadata ──────────────────────────────────────────

interface RouteMeta {
  title: string
  description: string
}

const ROUTE_META: Record<string, RouteMeta> = {
  '/dashboard':     { title: 'Dashboard',     description: 'Security operations overview' },
  '/upload':        { title: 'Upload',         description: 'Ingest log files and forensic artifacts' },
  '/investigation': { title: 'Investigation',  description: 'Analyze threats and security incidents' },
  '/reports':       { title: 'Reports',        description: 'Generate and export security reports' },
  '/copilot':       { title: 'AI Copilot',     description: 'AI-powered security assistant' },
  '/settings':      { title: 'Settings',       description: 'Configure your environment' },
}

// ── Navbar component ────────────────────────────────────────

interface NavbarProps {
  /** Open the mobile sidebar drawer */
  onMenuToggle: () => void
  /** Desktop sidebar is currently open/expanded */
  sidebarOpen: boolean
  /** Viewport is mobile */
  isMobile: boolean
  /** Toggle desktop sidebar collapse */
  onSidebarToggle: () => void
}

export function Navbar({
  onMenuToggle,
  sidebarOpen: _sidebarOpen,
  isMobile,
  onSidebarToggle,
}: NavbarProps) {
  const location = useLocation()
  const meta = ROUTE_META[location.pathname] ?? { title: 'Sentinel AI', description: '' }

  const [userMenuOpen, setUserMenuOpen] = useState(false)
  const [notifOpen, setNotifOpen] = useState(false)
  const userMenuRef = useRef<HTMLDivElement>(null)
  const notifRef = useRef<HTMLDivElement>(null)

  /* Close dropdowns on outside click */
  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (userMenuRef.current && !userMenuRef.current.contains(e.target as Node)) {
        setUserMenuOpen(false)
      }
      if (notifRef.current && !notifRef.current.contains(e.target as Node)) {
        setNotifOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClick)
    return () => document.removeEventListener('mousedown', handleClick)
  }, [])

  return (
    <header
      className={cn(
        'sticky top-0 z-30 flex h-14 shrink-0 items-center gap-3',
        'border-b border-border bg-background/80 backdrop-blur-md px-4 lg:px-5',
      )}
    >
      {/* ── Left: toggle + breadcrumb ─────────────────────── */}
      <div className="flex items-center gap-2 min-w-0">
        {/* Mobile hamburger */}
        {isMobile ? (
          <Button
            variant="ghost"
            size="icon"
            onClick={onMenuToggle}
            aria-label="Open navigation"
          >
            <Menu className="h-4 w-4" />
          </Button>
        ) : (
          /* Desktop sidebar toggle */
          <Button
            variant="ghost"
            size="icon"
            onClick={onSidebarToggle}
            aria-label="Toggle sidebar"
          >
            <PanelLeft className="h-4 w-4" />
          </Button>
        )}

        {/* Page title */}
        <div className="hidden sm:block min-w-0">
          <p className="text-sm font-semibold text-foreground leading-none truncate">
            {meta.title}
          </p>
          {meta.description && (
            <p className="mt-0.5 text-[11px] text-muted-foreground hidden md:block truncate">
              {meta.description}
            </p>
          )}
        </div>
      </div>

      {/* ── Spacer ────────────────────────────────────────── */}
      <div className="flex-1" />

      {/* ── Right actions ─────────────────────────────────── */}
      <div className="flex items-center gap-1">
        {/* Search */}
        <Button variant="ghost" size="icon" aria-label="Search">
          <Search className="h-4 w-4" />
        </Button>

        {/* Notifications */}
        <div className="relative" ref={notifRef}>
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setNotifOpen(prev => !prev)}
            aria-label="Notifications"
          >
            <Bell className="h-4 w-4" />
          </Button>
          {/* Unread badge */}
          <span className="pointer-events-none absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-primary ring-2 ring-background" />

          {/* Dropdown */}
          {notifOpen && (
            <div className="absolute right-0 top-full mt-2 w-80 rounded-xl border border-border bg-card shadow-xl shadow-black/30 z-50">
              <div className="flex items-center justify-between border-b border-border px-4 py-3">
                <p className="text-sm font-semibold text-foreground">Notifications</p>
                <button
                  onClick={() => setNotifOpen(false)}
                  className="text-muted-foreground hover:text-foreground transition-colors"
                  aria-label="Close notifications"
                >
                  <X className="h-3.5 w-3.5" />
                </button>
              </div>
              <div className="flex flex-col items-center justify-center py-10">
                <Bell className="h-8 w-8 text-muted-foreground/40 mb-2" />
                <p className="text-xs text-muted-foreground">No new notifications</p>
              </div>
            </div>
          )}
        </div>

        {/* Divider */}
        <div className="mx-1 h-5 w-px bg-border" />

        {/* User avatar + dropdown */}
        <div className="relative" ref={userMenuRef}>
          <button
            onClick={() => setUserMenuOpen(prev => !prev)}
            className={cn(
              'flex items-center gap-2 rounded-lg px-2 py-1.5',
              'hover:bg-accent transition-colors',
            )}
            aria-label="User menu"
          >
            <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-violet-500 to-blue-600 text-[10px] font-bold text-white ring-2 ring-transparent hover:ring-primary/30 transition-all">
              SA
            </div>
            <div className="hidden md:block text-left">
              <p className="text-[12px] font-medium text-foreground leading-none">Admin User</p>
              <p className="text-[10px] text-muted-foreground leading-none mt-0.5">Administrator</p>
            </div>
            <ChevronDown
              className={cn(
                'hidden md:block h-3 w-3 text-muted-foreground transition-transform duration-200',
                userMenuOpen && 'rotate-180',
              )}
            />
          </button>

          {/* User dropdown */}
          {userMenuOpen && (
            <div className="absolute right-0 top-full mt-2 w-52 rounded-xl border border-border bg-card shadow-xl shadow-black/30 z-50 overflow-hidden">
              {/* User info header */}
              <div className="border-b border-border px-4 py-3">
                <p className="text-sm font-medium text-foreground">Admin User</p>
                <p className="text-[11px] text-muted-foreground">admin@sentinel.ai</p>
              </div>

              {/* Menu items */}
              <div className="p-1.5">
                {[
                  { icon: User, label: 'Profile' },
                  { icon: Settings, label: 'Settings' },
                ].map(({ icon: Icon, label }) => (
                  <button
                    key={label}
                    onClick={() => setUserMenuOpen(false)}
                    className="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-sm text-muted-foreground hover:bg-accent hover:text-foreground transition-colors"
                  >
                    <Icon className="h-3.5 w-3.5" />
                    {label}
                  </button>
                ))}
              </div>

              <div className="border-t border-border p-1.5">
                <button
                  onClick={() => setUserMenuOpen(false)}
                  className="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-sm text-destructive hover:bg-destructive/10 transition-colors"
                >
                  <LogOut className="h-3.5 w-3.5" />
                  Sign out
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  )
}
