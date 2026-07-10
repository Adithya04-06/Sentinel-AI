import type { LucideIcon } from 'lucide-react'

// ── Navigation ───────────────────────────────────────────────
export interface NavItem {
  id: string
  label: string
  path: string
  icon: LucideIcon
  badge?: number
  description?: string
}

// ── User & Auth ─────────────────────────────────────────────
export type UserRole = 'admin' | 'analyst' | 'viewer'

export interface User {
  id: string
  name: string
  email: string
  role: UserRole
  avatar?: string
}

// ── Notifications ────────────────────────────────────────────
export type NotificationType = 'info' | 'warning' | 'error' | 'success'

export interface Notification {
  id: string
  title: string
  message: string
  type: NotificationType
  timestamp: Date
  read: boolean
}

// ── Severity ─────────────────────────────────────────────────
export type Severity = 'critical' | 'high' | 'medium' | 'low' | 'info'

// ── Status ───────────────────────────────────────────────────
export type Status = 'active' | 'pending' | 'resolved' | 'archived' | 'draft'

// ── Pagination ───────────────────────────────────────────────
export interface PaginationMeta {
  page: number
  pageSize: number
  total: number
  totalPages: number
}

// ── API Response ─────────────────────────────────────────────
export interface ApiResponse<T> {
  data: T
  meta?: PaginationMeta
  message?: string
}

export interface ApiError {
  code: string
  message: string
  details?: Record<string, unknown>
}

// ── File Upload ──────────────────────────────────────────────
export type FileFormat = 'evtx' | 'pcap' | 'json' | 'csv' | 'syslog' | 'xml' | 'txt'

export type UploadStatus = 'queued' | 'uploading' | 'parsing' | 'complete' | 'failed'

export interface UploadedFile {
  id: string
  name: string
  size: number
  format: FileFormat
  status: UploadStatus
  progress: number
  uploadedAt: Date
}

// ── Investigation ────────────────────────────────────────────
export interface Investigation {
  id: string
  title: string
  description?: string
  severity: Severity
  status: Status
  createdAt: Date
  updatedAt: Date
  assignedTo?: string
}

// ── Report ───────────────────────────────────────────────────
export type ReportFormat = 'pdf' | 'csv' | 'json' | 'html'
export type ReportStatus = 'generating' | 'ready' | 'failed'

export interface Report {
  id: string
  title: string
  type: string
  status: ReportStatus
  format: ReportFormat
  createdAt: Date
  fileSize?: number
}

// ── Theme ────────────────────────────────────────────────────
export type Theme = 'dark' | 'light' | 'system'
