import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Settings, User, Bell, Shield, Database, Key, Copy,
  RefreshCw, Server, Cpu, BrainCircuit, ScanLine, Activity,
  Users, History, AlertTriangle, ShieldAlert, Laptop,
  LogOut, Mail, FileText, Bot, ChevronRight, Clock, Share2
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'
import { PageHeader } from '@/components/common/PageHeader'

// ── Shared UI Components ──────────────────────────────────────────────────

function ToggleSwitch({ enabled, onToggle }: { enabled: boolean, onToggle?: () => void }) {
  return (
    <button
      onClick={onToggle}
      className={cn(
        "relative inline-flex h-5 w-9 shrink-0 cursor-pointer items-center justify-center rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 focus:ring-offset-background",
        enabled ? "bg-primary" : "bg-muted"
      )}
      role="switch"
      aria-checked={enabled}
    >
      <span className="sr-only">Use setting</span>
      <span
        aria-hidden="true"
        className={cn(
          "pointer-events-none absolute left-0 inline-block h-4 w-4 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out",
          enabled ? "translate-x-4" : "translate-x-0"
        )}
      />
    </button>
  )
}

function SectionTitle({ title, desc }: { title: string, desc: string }) {
  return (
    <div className="mb-5">
      <h3 className="text-sm font-semibold text-foreground">{title}</h3>
      <p className="text-[11px] text-muted-foreground mt-0.5">{desc}</p>
    </div>
  )
}

function InputGroup({ label, placeholder, defaultValue }: { label: string, placeholder?: string, defaultValue?: string }) {
  return (
    <div className="flex flex-col gap-1.5">
      <label className="text-xs font-medium text-foreground">{label}</label>
      <input
        type="text"
        placeholder={placeholder}
        defaultValue={defaultValue}
        className="h-9 w-full rounded-md border border-border bg-background px-3 text-sm text-foreground focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary/50"
      />
    </div>
  )
}

// ── Tab Sections ────────────────────────────────────────────────────────────

function GeneralTab() {
  return (
    <div className="space-y-6">
      {/* Profile Card */}
      <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
        <SectionTitle title="Profile" desc="Manage your personal information." />
        <div className="flex flex-col sm:flex-row items-start sm:items-center gap-5">
          <div className="flex h-20 w-20 shrink-0 items-center justify-center rounded-full bg-primary/10 border-2 border-primary/20 text-xl font-bold text-primary">
            AD
          </div>
          <div className="flex-1 space-y-1">
            <h4 className="text-lg font-semibold text-foreground">Alex Developer</h4>
            <p className="text-sm text-muted-foreground">alex.dev@sentinel.ai</p>
            <div className="flex flex-wrap gap-2 pt-2">
              <span className="inline-flex rounded-md bg-secondary px-2 py-0.5 text-xs font-medium text-secondary-foreground">Platform Admin</span>
              <span className="inline-flex rounded-md bg-secondary px-2 py-0.5 text-xs font-medium text-secondary-foreground">Engineering</span>
            </div>
          </div>
          <Button variant="outline" className="mt-4 sm:mt-0 shrink-0 bg-background">Edit Profile</Button>
        </div>
      </div>

      {/* Organization Settings */}
      <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
        <SectionTitle title="Organization Settings" desc="Global settings for your company workspace." />
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
          <InputGroup label="Organization Name" defaultValue="Sentinel AI Inc." />
          <InputGroup label="Company ID" defaultValue="ORG-2026-99A" />
          <InputGroup label="Time Zone" defaultValue="UTC-08:00 (Pacific Time)" />
          <InputGroup label="Default Currency" defaultValue="USD ($)" />
          <InputGroup label="Country" defaultValue="United States" />
          <InputGroup label="Language" defaultValue="English (US)" />
        </div>
      </div>
    </div>
  )
}

function SecurityTab() {
  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
        <SectionTitle title="Security & Access" desc="Manage authentication and session policies." />
        <div className="divide-y divide-border/50">
          {[
            { title: 'Multi-Factor Authentication', desc: 'Require a second form of authentication at login.', icon: ShieldAlert, on: true },
            { title: 'Password Management', desc: 'Enforce password rotation every 90 days.', icon: Key, on: false },
            { title: 'Session Timeout', desc: 'Automatically log out inactive users after 30 minutes.', icon: Clock, on: true },
            { title: 'Device Management', desc: 'Require approval for logins from new devices.', icon: Laptop, on: true },
            { title: 'Login Alerts', desc: 'Send email notifications for logins from new IP addresses.', icon: Bell, on: false },
          ].map((item, idx) => (
            <div key={idx} className="flex items-center justify-between py-4 first:pt-0 last:pb-0">
              <div className="flex items-start gap-3">
                <div className="mt-0.5 flex h-8 w-8 items-center justify-center rounded-lg bg-secondary text-muted-foreground">
                  <item.icon className="h-4 w-4" />
                </div>
                <div>
                  <p className="text-sm font-medium text-foreground">{item.title}</p>
                  <p className="text-xs text-muted-foreground">{item.desc}</p>
                </div>
              </div>
              <ToggleSwitch enabled={item.on} />
            </div>
          ))}
        </div>
      </div>

      <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
        <SectionTitle title="API Keys" desc="Manage API credentials for programmatic access." />
        <div className="space-y-4">
          {[
            { name: 'Gemini API', prefix: 'gemini_sk_live_...' },
            { name: 'OCR Service', prefix: 'ocr_live_...' },
            { name: 'Backend API', prefix: 'sentinel_sk_...' },
          ].map((key, idx) => (
            <div key={idx} className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-lg border border-border bg-background p-3">
              <div>
                <p className="text-sm font-medium text-foreground">{key.name}</p>
                <code className="text-xs text-muted-foreground font-mono mt-1 block">{key.prefix}••••••••••••</code>
              </div>
              <div className="flex items-center gap-2">
                <Button variant="outline" size="sm" className="h-8 px-2 bg-card text-xs gap-1.5"><Copy className="h-3.5 w-3.5"/> Copy</Button>
                <Button variant="outline" size="sm" className="h-8 px-2 bg-card text-xs gap-1.5"><RefreshCw className="h-3.5 w-3.5"/> Regenerate</Button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

function AITab() {
  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
        <SectionTitle title="AI Configuration" desc="Manage active models and AI engines." />
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {[
            { name: 'Gemini AI', version: 'v1.5 Pro', desc: 'Advanced language model for context reasoning.', icon: Bot, status: 'Active', color: 'emerald' },
            { name: 'OCR Engine', version: 'v4.2.1', desc: 'Vision extraction for scanned invoices.', icon: ScanLine, status: 'Active', color: 'emerald' },
            { name: 'Random Forest', version: 'v2.0.4', desc: 'Predictive modeling for anomaly detection.', icon: BrainCircuit, status: 'Training', color: 'amber' },
          ].map((ai, idx) => (
            <div key={idx} className="flex flex-col justify-between rounded-lg border border-border/50 bg-background p-4 relative overflow-hidden group hover:border-primary/30 transition-colors">
              <div>
                <div className="flex items-center justify-between mb-3">
                  <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10 text-primary">
                    <ai.icon className="h-4 w-4" />
                  </div>
                  <span className={cn(
                    "inline-flex items-center rounded-full px-2 py-0.5 text-[10px] font-bold tracking-widest uppercase",
                    ai.color === 'emerald' ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20" : "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                  )}>
                    {ai.status}
                  </span>
                </div>
                <h4 className="text-sm font-semibold text-foreground flex items-center gap-2">
                  {ai.name} <span className="text-[10px] font-normal text-muted-foreground bg-secondary px-1.5 py-0.5 rounded">{ai.version}</span>
                </h4>
                <p className="mt-1.5 text-xs text-muted-foreground leading-relaxed">{ai.desc}</p>
              </div>
              <div className="mt-4 flex items-center justify-between border-t border-border/50 pt-3">
                <span className="text-xs font-medium text-foreground">Enabled</span>
                <ToggleSwitch enabled={true} />
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
        <SectionTitle title="System Status" desc="Real-time infrastructure health and latency." />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
          {[
            { name: 'Backend API', ms: '45ms', icon: Server },
            { name: 'Gemini Inference', ms: '820ms', icon: Bot },
            { name: 'OCR Service', ms: '1.2s', icon: ScanLine },
            { name: 'Primary DB', ms: '12ms', icon: Database },
            { name: 'Blob Storage', ms: '34ms', icon: Database },
          ].map((sys, idx) => (
            <div key={idx} className="rounded-lg border border-border/50 bg-background p-3 text-center">
              <div className="mx-auto mb-2 flex h-8 w-8 items-center justify-center rounded-full bg-emerald-500/10 text-emerald-400 ring-1 ring-emerald-500/20">
                <sys.icon className="h-4 w-4" />
              </div>
              <p className="text-[11px] font-medium text-foreground truncate">{sys.name}</p>
              <div className="mt-1 flex items-center justify-center gap-1.5 text-[10px] text-muted-foreground">
                <span className="relative flex h-1.5 w-1.5">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-1.5 w-1.5 bg-emerald-500"></span>
                </span>
                {sys.ms}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

function NotificationsTab() {
  return (
    <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
      <SectionTitle title="Notification Preferences" desc="Control how and when you receive alerts." />
      <div className="divide-y divide-border/50">
        {[
          { title: 'Email Alerts', desc: 'Receive critical alerts via email.', icon: Mail, on: true },
          { title: 'Fraud Notifications', desc: 'Push notifications for high-risk invoices.', icon: ShieldAlert, on: true },
          { title: 'Weekly Reports', desc: 'Automated weekly PDF summaries.', icon: FileText, on: false },
          { title: 'Investigation Updates', desc: 'Status changes on flagged invoices.', icon: Activity, on: true },
          { title: 'AI Recommendations', desc: 'Insights from Sentinel Copilot.', icon: Bot, on: true },
        ].map((item, idx) => (
          <div key={idx} className="flex items-center justify-between py-4 first:pt-0 last:pb-0">
            <div className="flex items-start gap-3">
              <div className="mt-0.5 flex h-8 w-8 items-center justify-center rounded-lg bg-secondary text-muted-foreground">
                <item.icon className="h-4 w-4" />
              </div>
              <div>
                <p className="text-sm font-medium text-foreground">{item.title}</p>
                <p className="text-xs text-muted-foreground">{item.desc}</p>
              </div>
            </div>
            <ToggleSwitch enabled={item.on} />
          </div>
        ))}
      </div>
    </div>
  )
}

function TeamTab() {
  const TEAM = [
    { name: 'Alex Developer', email: 'alex.dev@sentinel.ai', role: 'Admin', status: 'Active' },
    { name: 'Sarah Jenkins', email: 's.jenkins@sentinel.ai', role: 'Analyst', status: 'Active' },
    { name: 'Marcus Chen', email: 'm.chen@sentinel.ai', role: 'Viewer', status: 'Invited' },
    { name: 'Elena Rodriguez', email: 'elena.r@sentinel.ai', role: 'Analyst', status: 'Inactive' },
  ]
  return (
    <div className="rounded-xl border border-border bg-card shadow-sm overflow-hidden">
      <div className="p-5 border-b border-border">
        <SectionTitle title="Team Members" desc="Manage access and roles for your organization." />
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm whitespace-nowrap">
          <thead className="bg-muted/30 text-xs uppercase text-muted-foreground border-b border-border">
            <tr>
              <th className="px-5 py-3 font-medium">User</th>
              <th className="px-5 py-3 font-medium">Role</th>
              <th className="px-5 py-3 font-medium">Status</th>
              <th className="px-5 py-3 text-right font-medium">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border/50">
            {TEAM.map((user, idx) => (
              <tr key={idx} className="hover:bg-muted/20 transition-colors">
                <td className="px-5 py-4">
                  <div className="flex items-center gap-3">
                    <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center text-xs font-bold text-primary shrink-0">
                      {user.name.split(' ').map(n=>n[0]).join('')}
                    </div>
                    <div>
                      <p className="font-medium text-foreground text-sm">{user.name}</p>
                      <p className="text-xs text-muted-foreground">{user.email}</p>
                    </div>
                  </div>
                </td>
                <td className="px-5 py-4">
                  <span className="inline-flex rounded-md bg-secondary px-2 py-0.5 text-[11px] font-medium text-secondary-foreground">{user.role}</span>
                </td>
                <td className="px-5 py-4">
                  <span className={cn(
                    "inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 text-[10px] font-bold uppercase tracking-widest",
                    user.status === 'Active' ? "bg-emerald-500/10 text-emerald-400" :
                    user.status === 'Invited' ? "bg-amber-500/10 text-amber-400" : "bg-muted text-muted-foreground"
                  )}>
                    {user.status === 'Active' && <div className="h-1.5 w-1.5 rounded-full bg-emerald-400" />}
                    {user.status}
                  </span>
                </td>
                <td className="px-5 py-4 text-right">
                  <Button variant="ghost" size="sm" className="h-8 text-xs text-muted-foreground hover:text-foreground">Edit</Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function AuditTab() {
  const LOGS = [
    { action: 'Settings Updated', detail: 'Changed Default Currency to USD', time: '10 mins ago', icon: Settings },
    { action: 'Report Generated', detail: 'Q3 Fraud Analysis exported', time: '2 hours ago', icon: FileText },
    { action: 'Investigation Exported', detail: 'INV-2026-089 sent to Compliance', time: 'Yesterday', icon: Share2 },
    { action: 'Invoice Uploaded', detail: 'Batch of 15 invoices ingested', time: 'Yesterday', icon: Database },
    { action: 'Login', detail: 'Successful login from 192.168.1.42', time: '2 days ago', icon: LogOut },
  ]
  return (
    <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
      <SectionTitle title="Audit Log" desc="Security and activity timeline for your account." />
      <div className="relative space-y-4 pl-2 mt-6">
        <div className="absolute left-[15px] top-2 bottom-2 w-px bg-border" />
        {LOGS.map((log, idx) => (
          <div key={idx} className="relative pl-8">
            <div className="absolute left-0 top-1 h-8 w-8 rounded-full bg-background border border-border flex items-center justify-center shrink-0">
              <log.icon className="h-3.5 w-3.5 text-muted-foreground" />
            </div>
            <div>
              <p className="text-sm font-semibold text-foreground">{log.action}</p>
              <p className="text-xs text-muted-foreground mt-0.5">{log.detail}</p>
              <p className="text-[10px] text-muted-foreground/50 mt-1 uppercase tracking-wider">{log.time}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

function DangerTab() {
  return (
    <div className="rounded-xl border border-rose-500/30 bg-rose-500/5 p-5 shadow-sm">
      <div className="mb-5 flex items-center gap-2">
        <AlertTriangle className="h-5 w-5 text-rose-500" />
        <div>
          <h3 className="text-sm font-semibold text-rose-500">Danger Zone</h3>
          <p className="text-[11px] text-rose-400/80 mt-0.5">Destructive actions that cannot be undone.</p>
        </div>
      </div>
      <div className="space-y-3">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between p-4 rounded-lg border border-rose-500/20 bg-background/50">
          <div>
            <p className="text-sm font-medium text-foreground">Reset Preferences</p>
            <p className="text-xs text-muted-foreground mt-0.5">Reset all custom configurations to default.</p>
          </div>
          <Button variant="outline" className="mt-3 sm:mt-0 border-border bg-transparent text-foreground hover:bg-accent h-8 text-xs">Reset</Button>
        </div>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between p-4 rounded-lg border border-rose-500/20 bg-background/50">
          <div>
            <p className="text-sm font-medium text-foreground">Sign Out Everywhere</p>
            <p className="text-xs text-muted-foreground mt-0.5">Revoke all active sessions immediately.</p>
          </div>
          <Button variant="outline" className="mt-3 sm:mt-0 border-border bg-transparent text-foreground hover:bg-accent h-8 text-xs">Sign Out</Button>
        </div>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between p-4 rounded-lg border border-rose-500/30 bg-rose-500/10">
          <div>
            <p className="text-sm font-medium text-rose-400">Delete Account</p>
            <p className="text-xs text-rose-400/80 mt-0.5">Permanently delete your account and all data.</p>
          </div>
          <Button variant="destructive" className="mt-3 sm:mt-0 bg-rose-600 hover:bg-rose-700 text-white h-8 text-xs">Delete Account</Button>
        </div>
      </div>
    </div>
  )
}

// ── Main Page Layout ────────────────────────────────────────────────────────

const SETTINGS_TABS = [
  { id: 'general', label: 'General', icon: User },
  { id: 'security', label: 'Security', icon: Shield },
  { id: 'ai', label: 'AI & System', icon: Cpu },
  { id: 'notifications', label: 'Notifications', icon: Bell },
  { id: 'team', label: 'Team', icon: Users },
  { id: 'audit', label: 'Audit Log', icon: History },
  { id: 'danger', label: 'Danger Zone', icon: AlertTriangle },
]

export function SettingsPage() {
  const [activeTab, setActiveTab] = useState('general')

  return (
    <div className="flex h-full flex-col relative pb-20">
      
      {/* ── Header ────────────────────────────────────────── */}
      <PageHeader
        title="Settings"
        description="Manage your Sentinel AI platform, account, organization, security and preferences."
        icon={<Settings className="h-5 w-5" />}
      />

      <div className="flex flex-col md:flex-row gap-6 mt-6">
        
        {/* ── Vertical Navigation ────────────────────────────── */}
        <aside className="w-full md:w-56 shrink-0">
          <nav className="flex flex-row md:flex-col gap-1 overflow-x-auto md:overflow-visible pb-2 md:pb-0 scrollbar-none">
            {SETTINGS_TABS.map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={cn(
                  'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors whitespace-nowrap',
                  activeTab === tab.id
                    ? (tab.id === 'danger' ? 'bg-rose-500/10 text-rose-500' : 'bg-primary/10 text-primary')
                    : 'text-muted-foreground hover:bg-accent hover:text-foreground'
                )}
              >
                <tab.icon className="h-4 w-4 shrink-0" />
                <span>{tab.label}</span>
                {activeTab === tab.id && (
                  <ChevronRight className="ml-auto hidden h-4 w-4 shrink-0 opacity-50 md:block" />
                )}
              </button>
            ))}
          </nav>
        </aside>

        {/* ── Content Area ───────────────────────────────────── */}
        <div className="flex-1 min-w-0 max-w-4xl">
          <AnimatePresence mode="wait">
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.2 }}
            >
              {activeTab === 'general' && <GeneralTab />}
              {activeTab === 'security' && <SecurityTab />}
              {activeTab === 'ai' && <AITab />}
              {activeTab === 'notifications' && <NotificationsTab />}
              {activeTab === 'team' && <TeamTab />}
              {activeTab === 'audit' && <AuditTab />}
              {activeTab === 'danger' && <DangerTab />}
            </motion.div>
          </AnimatePresence>
        </div>
      </div>

      {/* ── Sticky Save Bar ───────────────────────────────── */}
      <div className="fixed bottom-0 left-0 right-0 z-50 flex items-center justify-end gap-3 border-t border-border bg-background/80 backdrop-blur-xl px-6 py-4 shadow-[0_-10px_40px_-10px_rgba(0,0,0,0.5)] lg:left-[240px]">
        <div className="max-w-4xl w-full mx-auto flex items-center justify-end gap-3 pl-[max(0px,calc(100%-64rem))]">
          <Button variant="outline" className="border-border bg-card text-foreground hover:bg-accent px-6">Cancel</Button>
          <Button className="bg-primary text-primary-foreground hover:bg-primary/90 px-6 shadow-lg shadow-primary/20">Save Changes</Button>
        </div>
      </div>

    </div>
  )
}
