import { useState, useEffect, useCallback } from 'react'

const STORAGE_KEY = 'sentinel-sidebar-open'
const DESKTOP_BREAKPOINT = 1024

interface SidebarState {
  /** Whether the sidebar is open on desktop */
  isOpen: boolean
  /** Whether the mobile drawer is open */
  isMobileOpen: boolean
  /** Whether the viewport is currently mobile-sized */
  isMobile: boolean
  /** Toggle desktop sidebar open/collapsed */
  toggle: () => void
  /** Toggle mobile drawer open/closed */
  toggleMobile: () => void
  /** Close mobile drawer */
  closeMobile: () => void
}

export function useSidebar(): SidebarState {
  const [isOpen, setIsOpen] = useState<boolean>(() => {
    if (typeof window === 'undefined') return true
    if (window.innerWidth < DESKTOP_BREAKPOINT) return false
    const stored = localStorage.getItem(STORAGE_KEY)
    return stored !== null ? stored === 'true' : true
  })

  const [isMobileOpen, setIsMobileOpen] = useState(false)
  const [isMobile, setIsMobile] = useState(
    () => typeof window !== 'undefined' && window.innerWidth < DESKTOP_BREAKPOINT,
  )

  useEffect(() => {
    const onResize = () => {
      const mobile = window.innerWidth < DESKTOP_BREAKPOINT
      setIsMobile(mobile)
      if (!mobile) setIsMobileOpen(false)
    }

    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [])

  const toggle = useCallback(() => {
    setIsOpen(prev => {
      const next = !prev
      try {
        localStorage.setItem(STORAGE_KEY, String(next))
      } catch {
        // ignore storage errors in sandboxed environments
      }
      return next
    })
  }, [])

  const toggleMobile = useCallback(() => setIsMobileOpen(prev => !prev), [])
  const closeMobile = useCallback(() => setIsMobileOpen(false), [])

  return { isOpen, isMobileOpen, isMobile, toggle, toggleMobile, closeMobile }
}
