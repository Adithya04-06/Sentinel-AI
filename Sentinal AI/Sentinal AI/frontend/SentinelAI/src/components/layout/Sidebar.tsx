import { NavLink } from 'react-router-dom'
import {
  Shield,
  LayoutDashboard,
  CloudUpload,
  FileSearch2,
  BarChart3,
  Sparkles,
  Settings,
  ChevronLeft,
  ChevronRight,
  LogOut,
  X,
} from 'lucide-react'
import { cn } from '@/lib/utils'
import type { LucideIcon } from 'lucide-react'

// ── Nav item definitions ────────────────────────────────────

interface NavItem {
  id: string
  label: string
  path: string
  icon: LucideIcon
  badge?: number
}

const MAIN_NAV: NavItem[] = [
  {
    id: 'dashboard',
    label: 'Dashboard',
    path: '/dashboard',
    icon: LayoutDashboard,
  },
  {
    id: 'upload',
    label: 'Upload',
    path: '/upload',
    icon: CloudUpload,
  },
  {
    id: 'investigation',
    label: 'Investigation',
    path: '/investigation',
    icon: FileSearch2,
  },
  {
    id: 'reports',
    label: 'Reports',
    path: '/reports',
    icon: BarChart3,
  },
  {
    id: 'copilot',
    label: 'AI Copilot',
    path: '/copilot',
    icon: Sparkles,
  },
]

const BOTTOM_NAV: NavItem[] = [
  {
    id: 'settings',
    label: 'Settings',
    path: '/settings',
    icon: Settings,
  },
]

// ── Sidebar component ───────────────────────────────────────

interface SidebarProps {
  /** Whether sidebar is open (desktop: expanded; mobile: visible) */
  isOpen: boolean
  /** True when viewport is below the lg breakpoint */
  isMobile: boolean
  /** Toggle desktop collapse */
  onToggle: () => void
  /** Close mobile drawer */
  onClose: () => void
}

export function Sidebar({ isOpen, isMobile, onToggle, onClose }: SidebarProps) {
  return (
    <aside
      className={cn(
        'fixed inset-y-0 left-0 z-50 flex flex-col',
        'bg-sidebar border-r border-sidebar-border',
        'transition-all duration-300 ease-in-out',
        isMobile
          ? cn('w-64', isOpen ? 'translate-x-0 shadow-2xl shadow-black/50' : '-translate-x-full')
          : cn(isOpen ? 'w-60' : 'w-[72px]'),
      )}
    >
      {/* ── Logo ─────────────────────────────────────────── */}
      <div
        className={cn(
          'flex h-14 shrink-0 items-center border-b border-sidebar-border',
          'transition-all duration-300',
          isOpen ? 'gap-2.5 px-4' : 'justify-center',
        )}
      >
        {/* Shield icon with animated ping */}
        <div className="relative shrink-0">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-blue-500 via-blue-600 to-indigo-700 shadow-lg shadow-blue-500/30 glow-primary-sm">
            <Shield className="h-4 w-4 text-white" strokeWidth={2.5} />
          </div>
          <span className="absolute -right-0.5 -top-0.5 flex h-2.5 w-2.5">
            <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-60" />
            <span className="relative inline-flex h-2.5 w-2.5 rounded-full bg-emerald-400 ring-1 ring-sidebar" />
          </span>
        </div>

        {/* Brand text */}
        {isOpen && (
          <div className="min-w-0 flex-1">
            <p className="text-[13px] font-bold uppercase tracking-[0.15em] text-foreground leading-none">
              Sentinel
            </p>
            <p className="mt-0.5 text-[10px] font-semibold tracking-widest text-primary uppercase leading-none">
              AI Platform
            </p>
          </div>
        )}

        {/* Mobile close button */}
        {isMobile && isOpen && (
          <button
            onClick={onClose}
            className="ml-auto flex h-6 w-6 shrink-0 items-center justify-center rounded-md text-muted-foreground hover:bg-sidebar-accent hover:text-foreground transition-colors"
            aria-label="Close sidebar"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        )}
      </div>

      {/* ── Main navigation ───────────────────────────────── */}
      <nav className="flex flex-1 flex-col gap-0.5 overflow-y-auto py-4 px-2">
        {isOpen && (
          <p className="mb-1 px-2 text-[10px] font-semibold uppercase tracking-widest text-muted-foreground/60">
            Main Menu
          </p>
        )}
        {MAIN_NAV.map(item => (
          <SidebarNavItem
            key={item.id}
            item={item}
            isOpen={isOpen}
            onClick={isMobile ? onClose : undefined}
          />
        ))}
      </nav>

      {/* ── Bottom section ────────────────────────────────── */}
      <div className="shrink-0 border-t border-sidebar-border py-3 px-2">
        {/* Settings nav item */}
        {BOTTOM_NAV.map(item => (
          <SidebarNavItem
            key={item.id}
            item={item}
            isOpen={isOpen}
            onClick={isMobile ? onClose : undefined}
          />
        ))}

        {/* Divider */}
        <div className="my-2 h-px bg-sidebar-border" />

        {/* User account row */}
        <div
          className={cn(
            'group flex cursor-pointer items-center gap-2.5 rounded-lg p-2',
            'transition-colors hover:bg-sidebar-accent',
            !isOpen && 'justify-center',
          )}
        >
          {/* Avatar */}
          <div className="relative shrink-0">
            <div className="flex h-7 w-7 items-center justify-center rounded-full bg-gradient-to-br from-violet-500 to-blue-600 text-[10px] font-bold text-white">
              SA
            </div>
            <span className="absolute -bottom-px -right-px h-2.5 w-2.5 rounded-full bg-emerald-400 ring-1 ring-sidebar" />
          </div>

          {isOpen && (
            <>
              <div className="min-w-0 flex-1">
                <p className="truncate text-[12px] font-medium text-foreground leading-none">
                  Admin User
                </p>
                <p className="mt-0.5 truncate text-[11px] text-muted-foreground leading-none">
                  admin@sentinel.ai
                </p>
              </div>
              <LogOut className="h-3.5 w-3.5 shrink-0 text-muted-foreground opacity-0 transition-opacity group-hover:opacity-100" />
            </>
          )}
        </div>
      </div>

      {/* ── Desktop collapse toggle ────────────────────────── */}
      {!isMobile && (
        <button
          onClick={onToggle}
          className={cn(
            'absolute -right-3 top-[4.5rem] z-10',
            'flex h-6 w-6 items-center justify-center rounded-full',
            'border border-sidebar-border bg-sidebar shadow-md',
            'text-muted-foreground',
            'hover:border-primary/40 hover:bg-sidebar-accent hover:text-primary',
            'transition-all duration-200',
          )}
          aria-label={isOpen ? 'Collapse sidebar' : 'Expand sidebar'}
        >
          {isOpen ? (
            <ChevronLeft className="h-3 w-3" />
          ) : (
            <ChevronRight className="h-3 w-3" />
          )}
        </button>
      )}
    </aside>
  )
}

// ── Individual nav item ─────────────────────────────────────

interface SidebarNavItemProps {
  item: NavItem
  isOpen: boolean
  onClick?: () => void
}

function SidebarNavItem({ item, isOpen, onClick }: SidebarNavItemProps) {
  const Icon = item.icon

  return (
    <div className="group/nav relative">
      <NavLink
        to={item.path}
        onClick={onClick}
        className={({ isActive }) =>
          cn(
            'flex items-center rounded-lg border-l-2 text-[13px] font-medium',
            'transition-colors duration-150 select-none',
            isOpen ? 'gap-2.5 py-2 pl-2.5 pr-3' : 'justify-center py-2.5 w-full',
            isActive
              ? 'border-primary bg-primary/10 text-primary'
              : [
                  'border-transparent text-muted-foreground',
                  'hover:bg-sidebar-accent hover:text-sidebar-accent-foreground',
                  'hover:border-border',
                ].join(' '),
          )
        }
      >
        <Icon className={cn('shrink-0 transition-colors', isOpen ? 'h-4 w-4' : 'h-[18px] w-[18px]')} />

        {isOpen && <span className="truncate">{item.label}</span>}

        {isOpen && item.badge !== undefined && (
          <span className="ml-auto flex h-4 min-w-[1rem] items-center justify-center rounded-full bg-primary/15 px-1 text-[10px] font-semibold text-primary">
            {item.badge}
          </span>
        )}
      </NavLink>

      {/* Floating tooltip — visible only when collapsed */}
      {!isOpen && (
        <div
          className={cn(
            'pointer-events-none absolute left-full top-1/2 z-[60] ml-3 -translate-y-1/2',
            'rounded-md border border-border bg-popover px-2.5 py-1.5 shadow-lg',
            'text-[12px] font-medium text-popover-foreground whitespace-nowrap',
            'opacity-0 group-hover/nav:opacity-100 transition-opacity duration-150',
          )}
        >
          {item.label}
          {/* Arrow */}
          <span className="absolute right-full top-1/2 -translate-y-1/2 border-[4px] border-transparent border-r-border" />
        </div>
      )}
    </div>
  )
}
