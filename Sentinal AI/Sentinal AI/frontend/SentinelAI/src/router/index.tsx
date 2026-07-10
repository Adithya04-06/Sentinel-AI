import { createBrowserRouter, Navigate } from 'react-router-dom'
import { AppLayout } from '@/layouts/AppLayout'
import { LoginPage } from '@/pages/Login'
import { DashboardPage } from '@/pages/Dashboard'
import { UploadPage } from '@/pages/Upload'
import { InvestigationPage } from '@/pages/Investigation'
import { ReportsPage } from '@/pages/Reports'
import { CopilotPage } from '@/pages/Copilot'
import { SettingsPage } from '@/pages/Settings'

/**
 * Sentinel AI Router
 *
 * Route hierarchy:
 *   /login              → LoginPage  (outside AppLayout, no sidebar/navbar)
 *   /                   → AppLayout
 *     index             → redirect to /dashboard
 *     /dashboard        → DashboardPage
 *     /upload           → UploadPage
 *     /investigation    → InvestigationPage
 *     /reports          → ReportsPage
 *     /copilot          → CopilotPage
 *     /settings         → SettingsPage
 *
 * Authentication guards will be added to the AppLayout route once
 * the auth service is implemented.
 */
export const router = createBrowserRouter([
  /* ── Public routes ────────────────────────────────────────── */
  {
    path: '/login',
    element: <LoginPage />,
  },

  /* ── Protected app routes (wrapped in AppLayout) ──────────── */
  {
    path: '/',
    element: <AppLayout />,
    children: [
      /* Root redirect */
      {
        index: true,
        element: <Navigate to="/dashboard" replace />,
      },

      /* Main sections */
      {
        path: 'dashboard',
        element: <DashboardPage />,
      },
      {
        path: 'upload',
        element: <UploadPage />,
      },
      {
        path: 'investigation',
        element: <InvestigationPage />,
      },
      {
        path: 'reports',
        element: <ReportsPage />,
      },
      {
        path: 'copilot',
        element: <CopilotPage />,
      },
      {
        path: 'settings',
        element: <SettingsPage />,
      },
    ],
  },
])
