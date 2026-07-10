import { Shield, Mail, Lock, Eye, EyeOff } from 'lucide-react'
import { useState } from 'react'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'

/**
 * LoginPage
 *
 * Full-screen authentication screen.
 * Displayed outside the AppLayout — no sidebar or navbar.
 * No authentication logic is implemented at this stage.
 */
export function LoginPage() {
  const [showPassword, setShowPassword] = useState(false)

  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-background">
      {/* Background glow blobs */}
      <div className="pointer-events-none absolute inset-0 overflow-hidden">
        <div className="absolute -left-40 -top-40 h-96 w-96 rounded-full bg-blue-600/10 blur-3xl" />
        <div className="absolute -bottom-40 -right-40 h-96 w-96 rounded-full bg-indigo-600/10 blur-3xl" />
        <div className="absolute left-1/2 top-1/2 h-64 w-64 -translate-x-1/2 -translate-y-1/2 rounded-full bg-primary/5 blur-2xl" />
      </div>

      {/* Dot grid */}
      <div className="pointer-events-none absolute inset-0 bg-grid-pattern opacity-40" />

      {/* Login card */}
      <div className="relative z-10 w-full max-w-sm px-4">
        <div className="rounded-2xl border border-border bg-card p-8 shadow-2xl shadow-black/40">
          {/* Logo */}
          <div className="mb-8 flex flex-col items-center gap-3">
            <div className="relative">
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-blue-500 via-blue-600 to-indigo-700 shadow-xl shadow-blue-500/30 glow-primary">
                <Shield className="h-7 w-7 text-white" strokeWidth={2.5} />
              </div>
              <span className="absolute -right-1 -top-1 flex h-3.5 w-3.5">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-60" />
                <span className="relative inline-flex h-3.5 w-3.5 rounded-full bg-emerald-400 ring-2 ring-card" />
              </span>
            </div>

            <div className="text-center">
              <h1 className="text-lg font-bold uppercase tracking-[0.15em] text-foreground">
                Sentinel AI
              </h1>
              <p className="mt-0.5 text-xs text-muted-foreground">
                Security Operations Platform
              </p>
            </div>
          </div>

          {/* Heading */}
          <div className="mb-6">
            <h2 className="text-xl font-bold text-foreground">Sign in</h2>
            <p className="mt-1 text-sm text-muted-foreground">
              Access your security operations centre
            </p>
          </div>

          {/* Form */}
          <form className="space-y-4" onSubmit={e => e.preventDefault()}>
            {/* Email */}
            <div className="space-y-1.5">
              <label htmlFor="email" className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
                Email address
              </label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                <input
                  id="email"
                  type="email"
                  placeholder="admin@sentinel.ai"
                  className={cn(
                    'h-10 w-full rounded-lg border border-border bg-input pl-9 pr-4 text-sm',
                    'text-foreground placeholder:text-muted-foreground/50',
                    'focus:border-primary/60 focus:outline-none focus:ring-2 focus:ring-primary/20',
                    'transition-colors',
                  )}
                />
              </div>
            </div>

            {/* Password */}
            <div className="space-y-1.5">
              <label htmlFor="password" className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
                Password
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                <input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  placeholder="••••••••"
                  className={cn(
                    'h-10 w-full rounded-lg border border-border bg-input pl-9 pr-10 text-sm',
                    'text-foreground placeholder:text-muted-foreground/50',
                    'focus:border-primary/60 focus:outline-none focus:ring-2 focus:ring-primary/20',
                    'transition-colors',
                  )}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(v => !v)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground transition-colors"
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                >
                  {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
            </div>

            {/* Forgot password */}
            <div className="flex justify-end">
              <button
                type="button"
                className="text-xs text-primary hover:text-primary/80 transition-colors"
              >
                Forgot password?
              </button>
            </div>

            {/* Submit */}
            <Button
              type="submit"
              className="w-full bg-primary text-primary-foreground hover:bg-primary/90"
            >
              Sign in
            </Button>
          </form>

          {/* Footer */}
          <p className="mt-6 text-center text-[11px] text-muted-foreground">
            Protected by enterprise-grade security.{' '}
            <span className="text-emerald-400">●</span> All connections encrypted.
          </p>
        </div>
      </div>
    </div>
  )
}
