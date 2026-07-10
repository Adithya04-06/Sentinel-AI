import { Outlet } from 'react-router-dom'
import { cn } from '@/lib/utils'
import { Sidebar } from '@/components/layout/Sidebar'
import { Navbar } from '@/components/layout/Navbar'
import { useSidebar } from '@/hooks/useSidebar'

/**
 * AppLayout
 *
 * Root layout for all authenticated routes.
 * Composed of:
 *   - A fixed Sidebar (desktop: collapsible; mobile: overlay drawer)
 *   - A sticky Navbar at the top of the main content area
 *   - A scrollable <main> region that renders child routes via <Outlet>
 *
 * The main content shifts with the sidebar width on desktop using
 * Tailwind's `ml-*` transition — no JS-driven layout reflow.
 */
export function AppLayout() {
  const { isOpen, isMobileOpen, isMobile, toggle, toggleMobile, closeMobile } = useSidebar()

  return (
    <div className="flex h-screen overflow-hidden bg-background">
      {/* ── Mobile backdrop ────────────────────────────────── */}
      {isMobile && isMobileOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm lg:hidden"
          onClick={closeMobile}
          aria-hidden="true"
        />
      )}

      {/* ── Sidebar ───────────────────────────────────────── */}
      <Sidebar
        isOpen={isMobile ? isMobileOpen : isOpen}
        isMobile={isMobile}
        onToggle={toggle}
        onClose={closeMobile}
      />

      {/* ── Main area ──────────────────────────────────────── */}
      <div
        className={cn(
          'flex flex-1 flex-col overflow-hidden',
          'transition-[margin] duration-300 ease-in-out',
          // Shift content right of sidebar on desktop only
          !isMobile && (isOpen ? 'ml-60' : 'ml-[72px]'),
        )}
      >
        {/* Sticky top navbar */}
        <Navbar
          onMenuToggle={toggleMobile}
          sidebarOpen={isOpen}
          isMobile={isMobile}
          onSidebarToggle={toggle}
        />

        {/* Page content */}
        <main className="flex-1 overflow-y-auto">
          {/* Subtle dot-grid background */}
          <div className="min-h-full bg-grid-pattern">
            <div className="min-h-full p-4 md:p-6 lg:p-8">
              <Outlet />
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}
