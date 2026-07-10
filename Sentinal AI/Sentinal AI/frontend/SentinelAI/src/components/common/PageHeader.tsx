import type { ReactNode } from 'react'
import { cn } from '@/lib/utils'

interface PageHeaderProps {
  /** Main page heading */
  title: string
  /** Supporting description shown below the title */
  description?: string
  /** Optional icon displayed in a pill to the left of the title */
  icon?: ReactNode
  /** Action buttons / controls rendered on the right */
  actions?: ReactNode
  /** Additional className for the wrapper */
  className?: string
}

/**
 * PageHeader
 *
 * Reusable top-of-page header used by every route.
 * Renders a title, optional description, icon pill, and a slot for
 * action buttons.
 */
export function PageHeader({
  title,
  description,
  icon,
  actions,
  className,
}: PageHeaderProps) {
  return (
    <div className={cn('mb-6 flex items-start justify-between gap-4', className)}>
      {/* Left: icon + text */}
      <div className="flex items-center gap-3 min-w-0">
        {icon && (
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary ring-1 ring-primary/20">
            {icon}
          </div>
        )}
        <div className="min-w-0">
          <h1 className="text-2xl font-bold tracking-tight text-foreground truncate">
            {title}
          </h1>
          {description && (
            <p className="mt-0.5 text-sm text-muted-foreground">{description}</p>
          )}
        </div>
      </div>

      {/* Right: actions */}
      {actions && (
        <div className="flex shrink-0 items-center gap-2">{actions}</div>
      )}
    </div>
  )
}
