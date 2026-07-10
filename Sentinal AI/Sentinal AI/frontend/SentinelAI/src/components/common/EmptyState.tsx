import type { ReactNode } from 'react'
import { cn } from '@/lib/utils'

interface EmptyStateProps {
  /** Lucide icon element or any React node */
  icon?: ReactNode
  /** Short heading */
  title: string
  /** Longer supporting text */
  description?: string
  /** Optional call-to-action */
  action?: ReactNode
  /** Additional className */
  className?: string
}

/**
 * EmptyState
 *
 * Dashed-border placeholder shown when a section has no data yet.
 * Accepts an icon, title, description, and an optional CTA button.
 */
export function EmptyState({
  icon,
  title,
  description,
  action,
  className,
}: EmptyStateProps) {
  return (
    <div
      className={cn(
        'flex flex-col items-center justify-center rounded-xl',
        'border border-dashed border-border bg-card/40',
        'px-8 py-16 text-center',
        className,
      )}
    >
      {icon && (
        <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-muted text-muted-foreground">
          {icon}
        </div>
      )}

      <h3 className="text-sm font-semibold text-foreground">{title}</h3>

      {description && (
        <p className="mt-1.5 max-w-xs text-sm text-muted-foreground">
          {description}
        </p>
      )}

      {action && <div className="mt-5">{action}</div>}
    </div>
  )
}
