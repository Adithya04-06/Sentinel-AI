import { motion } from 'framer-motion'
import type { Variants } from 'framer-motion'
import {
  FileText,
  AlertTriangle,
  BrainCircuit,
  Bot,
  Download,
  Flag,
  ShieldAlert,
  Building2,
  Calendar,
  CreditCard,
  DollarSign,
  Hash,
  Activity,
  FileCheck2,
  AlertOctagon,
  Info,
  ShieldCheck,
  AlertCircle
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'
import { useLocation } from 'react-router-dom'
import { useAnalysisStore } from '@/hooks/useAnalysisStore'


// ── Animations ──────────────────────────────────────────────────────────────

const containerVariants: Variants = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.1 }
  }
}

const itemVariants: Variants = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0, transition: { type: 'spring', stiffness: 300, damping: 24 } }
}

// ── Helper Components ───────────────────────────────────────────────────────

function RadialScore({ score, riskLevel }: { score: number | undefined | null; riskLevel?: string }) {
  const radius = 46
  const circumference = 2 * Math.PI * radius
  const hasScore = score !== undefined && score !== null && !isNaN(Number(score))
  const numericScore = hasScore ? Number(score) : 0
  const offset = circumference - (numericScore / 100) * circumference

  // Resolve riskLevel or calculate using backend-aligned thresholds
  const level = (riskLevel ? riskLevel.toUpperCase() : (numericScore < 40 ? 'LOW' : numericScore < 75 ? 'MEDIUM' : 'HIGH'))

  // Define styling dynamically based on the risk level
  const styles = {
    LOW: {
      text: 'Low Risk',
      colorClass: 'text-emerald-500',
      badgeClass: 'border-emerald-500/30 bg-emerald-500/15 text-emerald-400',
      glow: 'drop-shadow-[0_0_8px_rgba(16,185,129,0.5)]',
      icon: ShieldCheck
    },
    MEDIUM: {
      text: 'Medium Risk',
      colorClass: 'text-amber-500',
      badgeClass: 'border-amber-500/30 bg-amber-500/15 text-amber-400',
      glow: 'drop-shadow-[0_0_8px_rgba(245,158,11,0.5)]',
      icon: AlertCircle
    },
    HIGH: {
      text: 'High Risk',
      colorClass: 'text-rose-500',
      badgeClass: 'border-rose-500/30 bg-rose-500/15 text-rose-400',
      glow: 'drop-shadow-[0_0_8px_rgba(244,63,94,0.5)]',
      icon: ShieldAlert
    }
  }

  const currentStyle = styles[level as 'LOW' | 'MEDIUM' | 'HIGH'] || styles.LOW
  const Icon = currentStyle.icon

  return (
    <div className="flex flex-col items-center justify-center">
      {/* Circle and Centered Percentage Container */}
      <div className="relative h-32 w-32 flex items-center justify-center">
        <svg className="h-32 w-32 -rotate-90 transform">
          {/* Background Circle */}
          <circle
            className="text-muted"
            strokeWidth="10"
            stroke="currentColor"
            fill="transparent"
            r={radius}
            cx="64"
            cy="64"
          />
          {/* Progress Circle */}
          <motion.circle
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset: offset }}
            transition={{ duration: 1.5, ease: 'easeOut', delay: 0.2 }}
            className={cn(currentStyle.colorClass, currentStyle.glow)}
            strokeWidth="10"
            strokeDasharray={circumference}
            strokeLinecap="round"
            stroke="currentColor"
            fill="transparent"
            r={radius}
            cx="64"
            cy="64"
          />
        </svg>
        <div className="absolute flex flex-col items-center justify-center">
          <span className="text-3xl font-bold text-foreground tracking-tighter">
            {hasScore ? `${numericScore}%` : 'N/A'}
          </span>
        </div>
      </div>

      {/* Risk Badge */}
      <div className={cn("mt-4 inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-bold uppercase tracking-widest", currentStyle.badgeClass)}>
        <Icon className="h-3.5 w-3.5" />
        {currentStyle.text}
      </div>
    </div>
  )
}

function AnomalyIcon({ type }: { type: string }) {
  if (type === 'critical') return <ShieldAlert className="h-5 w-5 text-rose-500" />
  if (type === 'high') return <AlertOctagon className="h-5 w-5 text-amber-500" />
  return <AlertTriangle className="h-5 w-5 text-yellow-500" />
}

/**
 * InvestigationPage
 */
export function InvestigationPage() {
  const { state: locationState } = useLocation()
  const { latestAnalysis } = useAnalysisStore()
  const state = locationState || latestAnalysis

  // Determine dynamic risk level using backend-supplied values or threshold fallback
  const riskScore = state?.prediction_result?.risk_score != null ? Number(state.prediction_result.risk_score) : 0
  const level = (state?.prediction_result?.risk_level || (riskScore < 40 ? 'LOW' : riskScore < 75 ? 'MEDIUM' : 'HIGH')).toUpperCase()

  // Random Forest model card dynamic styles
  const cardStyles = {
    LOW: {
      border: 'border-emerald-500/20 bg-emerald-500/5 ring-emerald-500/10',
      iconContainer: 'bg-emerald-500/20 text-emerald-400',
      borderTop: 'border-emerald-500/10',
      predText: 'text-emerald-400'
    },
    MEDIUM: {
      border: 'border-amber-500/20 bg-amber-500/5 ring-amber-500/10',
      iconContainer: 'bg-amber-500/20 text-amber-400',
      borderTop: 'border-amber-500/10',
      predText: 'text-amber-400'
    },
    HIGH: {
      border: 'border-rose-500/20 bg-rose-500/5 ring-rose-500/10',
      iconContainer: 'bg-rose-500/20 text-rose-400',
      borderTop: 'border-rose-500/10',
      predText: 'text-rose-400'
    }
  }
  const rfStyle = cardStyles[level as 'LOW' | 'MEDIUM' | 'HIGH'] || cardStyles.LOW

  // Recommendations box dynamic styles
  const recommendationStyles = {
    LOW: {
      box: 'border-emerald-500/20 bg-emerald-500/10',
      text: 'text-emerald-400',
      iconColor: 'text-emerald-400'
    },
    MEDIUM: {
      box: 'border-amber-500/20 bg-amber-500/10',
      text: 'text-amber-400',
      iconColor: 'text-amber-400'
    },
    HIGH: {
      box: 'border-rose-500/20 bg-rose-500/10',
      text: 'text-rose-400',
      iconColor: 'text-rose-400'
    }
  }
  const recStyle = recommendationStyles[level as 'LOW' | 'MEDIUM' | 'HIGH'] || recommendationStyles.LOW

  // Format amount to nice currency format safely
  const formatAmount = (amount: any, currency: any) => {
    if (amount === undefined || amount === null) return 'N/A'
    const num = Number(amount)
    if (isNaN(num)) return String(amount)
    try {
      const currencyCode = typeof currency === 'string' && currency.trim() ? currency.trim().toUpperCase() : 'USD'
      return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: currencyCode.length === 3 ? currencyCode : 'USD',
      }).format(num)
    } catch (e) {
      return `$${num.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
    }
  }

  // Helper to format keys to Title Case
  const formatKey = (key: string) => {
    return key
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ')
  }

  // Dynamic OCR Fields for the OCR Table
  const getOcrFields = () => {
    if (!state?.ocr_result) return []
    return Object.entries(state.ocr_result).map(([key, val]) => {
      let displayValue = 'N/A'
      if (val !== null && val !== undefined && val !== '') {
        if (typeof val === 'object') {
          displayValue = JSON.stringify(val)
        } else {
          displayValue = String(val)
        }
      }
      return {
        field: formatKey(key),
        value: displayValue
      }
    })
  }

  const ocrFields = getOcrFields()

  // Dynamic Invoice Details mapping
  const invoiceDetails = [
    { label: 'Invoice Number', value: state?.ocr_result?.invoice_number ?? 'N/A', icon: Hash },
    { label: 'Vendor', value: state?.ocr_result?.vendor_name ?? 'N/A', icon: Building2 },
    { label: 'Invoice Date', value: state?.ocr_result?.invoice_date ?? 'N/A', icon: Calendar },
    { label: 'Due Date', value: state?.ocr_result?.due_date ?? state?.ocr_result?.payment_terms ?? 'N/A', icon: Calendar },
    { label: 'Amount', value: formatAmount(state?.ocr_result?.invoice_amount, state?.ocr_result?.currency), icon: DollarSign },
    { label: 'Currency', value: state?.ocr_result?.currency ?? 'N/A', icon: CreditCard },
  ]

  // Dynamic Anomalies list mapping
  const getAnomalyType = (flag: string) => {
    const f = flag.toLowerCase()
    if (f.includes('duplicate') || f.includes('not found') || f.includes('negative')) return 'critical'
    if (f.includes('fail') || f.includes('inconsistent') || f.includes('invalid')) return 'high'
    return 'medium'
  }

  const getAnomalyDesc = (flag: string) => {
    const f = flag.toLowerCase()
    if (f.includes('duplicate')) {
      return 'The invoice number has been processed previously in the database.'
    }
    if (f.includes('gst')) {
      return 'The GSTIN format did not match the statutory format verification.'
    }
    if (f.includes('vendor not found')) {
      return 'The vendor details were not verified in the active master list database.'
    }
    if (f.includes('date')) {
      return 'The document date is either in the future or invalid.'
    }
    if (f.includes('inconsistent')) {
      return 'Line items total mathematical calculation does not match invoice total.'
    }
    if (f.includes('zero or negative')) {
      return 'The billing total is less than or equal to zero, which is invalid.'
    }
    if (f.includes('ocr')) {
      return 'OCR extraction confidence score is below the threshold limit.'
    }
    if (f.includes('missing')) {
      return 'Mandatory invoice fields are missing from the extracted document data.'
    }
    return 'Verification engine flagged an anomaly during automated checklist run.'
  }

  // Flags from validation_result strictly
  const anomaliesFlags = state?.validation_result?.validation_flags ?? []
  const liveAnomalies = anomaliesFlags.map((flag: string) => ({
    title: flag,
    desc: getAnomalyDesc(flag),
    type: getAnomalyType(flag)
  }))

  // Format confidence percentage
  let confidenceStr = 'N/A'
  if (state?.prediction_result?.confidence !== undefined && state?.prediction_result?.confidence !== null) {
    const conf = state.prediction_result.confidence
    if (typeof conf === 'number') {
      confidenceStr = conf <= 1 ? `${(conf * 100).toFixed(0)}%` : `${conf}%`
    } else {
      confidenceStr = String(conf).includes('%') ? String(conf) : `${conf}%`
    }
  }

  // Format executive summary text
  const getExecutiveSummary = () => {
    if (!state?.executive_summary) return 'N/A'
    if (typeof state.executive_summary === 'string') return state.executive_summary
    return state.executive_summary.summary ?? 'N/A'
  }
  const execSummary = getExecutiveSummary()

  // Handle PDF report download click
  const handleDownloadPdf = () => {
    if (state?.pdf_report_url) {
      window.open(state.pdf_report_url, '_blank')
    } else {
      alert('PDF report URL not available.')
    }
  }

  return (
    <motion.div
      className="mx-auto max-w-7xl space-y-8"
      variants={containerVariants}
      initial="hidden"
      animate="show"
    >
      {/* ── Hero Section & Actions ──────────────────────────────────── */}
      <motion.div variants={itemVariants} className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
            Investigation
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            AI-powered fraud analysis results.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <Button 
            variant="outline" 
            className="gap-2 border-border bg-card hover:bg-accent text-foreground"
            onClick={handleDownloadPdf}
          >
            <Download className="h-4 w-4" />
            Download PDF
          </Button>
          <Button variant="destructive" className="gap-2 bg-rose-600 hover:bg-rose-700 text-white shadow-lg shadow-rose-900/20">
            <Flag className="h-4 w-4" />
            Flag Investigation
          </Button>
          <Button className="gap-2 bg-primary hover:bg-primary/90 text-primary-foreground shadow-lg shadow-primary/20">
            <FileText className="h-4 w-4" />
            Generate Report
          </Button>
        </div>
      </motion.div>

      {/* ── Top Row: Risk Score & Summary ───────────────────────────── */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        
        {/* Left Col: Risk Score & Random Forest */}
        <motion.div variants={itemVariants} className="flex flex-col gap-6 lg:col-span-1">
          {/* Fraud Risk Score */}
          <div className="flex flex-col items-center justify-center rounded-xl border border-border bg-card p-8 shadow-sm">
            <h2 className="mb-6 text-sm font-semibold uppercase tracking-wider text-muted-foreground">
              Fraud Risk Score
            </h2>
            <RadialScore score={state?.prediction_result?.risk_score} riskLevel={level} />
          </div>

          {/* Random Forest Prediction */}
          <div className={cn("rounded-xl border p-6 shadow-sm ring-1", rfStyle.border)}>
            <div className="mb-4 flex items-center gap-3">
              <div className={cn("flex h-10 w-10 items-center justify-center rounded-lg", rfStyle.iconContainer)}>
                <BrainCircuit className="h-5 w-5" />
              </div>
              <div>
                <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">Model</p>
                <p className="font-semibold text-foreground">Random Forest</p>
              </div>
            </div>
            <div className={cn("space-y-3 border-t pt-4", rfStyle.borderTop)}>
              <div className="flex justify-between items-center">
                <span className="text-sm text-muted-foreground">Prediction:</span>
                <span className={cn("text-sm font-bold", rfStyle.predText)}>
                  {state?.prediction_result?.prediction ?? 'N/A'}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-muted-foreground">Confidence:</span>
                <span className="text-sm font-bold text-foreground">
                  {confidenceStr}
                </span>
              </div>
            </div>
          </div>
        </motion.div>

        {/* Right Col: Invoice Summary Card */}
        <motion.div variants={itemVariants} className="rounded-xl border border-border bg-card p-6 shadow-sm lg:col-span-2">
          <div className="mb-6 flex items-center justify-between border-b border-border pb-4">
            <div>
              <h2 className="text-lg font-semibold text-foreground">Invoice Summary</h2>
              <p className="text-sm text-muted-foreground">Extracted metadata and billing details</p>
            </div>
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10 text-primary">
              <FileCheck2 className="h-5 w-5" />
            </div>
          </div>
          
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {invoiceDetails.map((detail, idx) => (
              <div key={idx} className="flex flex-col gap-1">
                <div className="flex items-center gap-2 text-muted-foreground">
                  <detail.icon className="h-4 w-4" />
                  <span className="text-xs font-medium uppercase tracking-wider">{detail.label}</span>
                </div>
                <p className="text-base font-semibold text-foreground pl-6">{detail.value}</p>
              </div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* ── Detected Anomalies ──────────────────────────────────────── */}
      <motion.div variants={itemVariants}>
        <h2 className="mb-4 text-base font-semibold text-foreground flex items-center gap-2">
          <Activity className="h-5 w-5 text-rose-400" />
          Detected Anomalies
        </h2>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {liveAnomalies.length > 0 ? (
            liveAnomalies.map((anomaly: any, idx: number) => (
              <div 
                key={idx} 
                className={cn(
                  'relative overflow-hidden rounded-xl border p-5 transition-all hover:-translate-y-1',
                  anomaly.type === 'critical' ? 'border-rose-500/30 bg-rose-500/5' :
                  anomaly.type === 'high' ? 'border-amber-500/30 bg-amber-500/5' :
                  'border-yellow-500/30 bg-yellow-500/5'
                )}
              >
                {/* Top Accent Line */}
                <div className={cn(
                  'absolute inset-x-0 top-0 h-1',
                  anomaly.type === 'critical' ? 'bg-rose-500' :
                  anomaly.type === 'high' ? 'bg-amber-500' :
                  'bg-yellow-500'
                )} />
                
                <div className="mb-3">
                  <AnomalyIcon type={anomaly.type} />
                </div>
                <h3 className="mb-2 text-sm font-semibold text-foreground leading-snug">{anomaly.title}</h3>
                <p className="text-xs text-muted-foreground leading-relaxed">{anomaly.desc}</p>
              </div>
            ))
          ) : (
            <div className="col-span-full flex flex-col items-center justify-center rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-8 text-center">
              <p className="text-sm font-semibold text-emerald-400">All automated verification checks passed.</p>
              <p className="text-xs text-muted-foreground mt-1">This invoice passed all automated verification checks without flagging any anomalies.</p>
            </div>
          )}
        </div>
      </motion.div>

      {/* ── Bottom Row: Table & AI Report ───────────────────────────── */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        
        {/* Left Col: OCR Fields Table */}
        <motion.div variants={itemVariants} className="rounded-xl border border-border bg-card shadow-sm lg:col-span-1 overflow-hidden flex flex-col">
          <div className="border-b border-border p-5">
            <h2 className="text-base font-semibold text-foreground">OCR Extracted Fields</h2>
            <p className="text-xs text-muted-foreground mt-1">Raw vision data</p>
          </div>
          <div className="flex-1 overflow-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-muted/30 text-xs uppercase text-muted-foreground border-b border-border">
                <tr>
                  <th className="px-5 py-3 font-medium">Field</th>
                  <th className="px-5 py-3 font-medium">Value</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/50">
                {ocrFields.length > 0 ? (
                  ocrFields.map((row: any, idx: number) => (
                    <tr key={idx} className="hover:bg-muted/20 transition-colors">
                      <td className="px-5 py-3 font-medium text-foreground">{row.field}</td>
                      <td className={cn(
                        'px-5 py-3',
                        row.value === 'N/A' || row.value === '[MISSING]' ? 'text-rose-400 font-semibold' : 'text-muted-foreground'
                      )}>
                        {row.value}
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td className="px-5 py-3 font-medium text-foreground">Status</td>
                    <td className="px-5 py-3 text-rose-400 font-semibold">N/A</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </motion.div>

        {/* Right Col: Gemini Investigation Report */}
        <motion.div variants={itemVariants} className="rounded-xl border border-indigo-500/20 bg-indigo-500/5 shadow-sm lg:col-span-2 relative overflow-hidden">
          {/* Subtle background glow */}
          <div className="absolute -top-24 -right-24 h-48 w-48 rounded-full bg-indigo-500/20 blur-3xl pointer-events-none" />
          
          <div className="flex items-center gap-3 border-b border-indigo-500/10 p-6">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-indigo-500/20 text-indigo-400 ring-1 ring-indigo-500/30">
              <Bot className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-foreground">Gemini Investigation Report</h2>
              <p className="text-sm text-indigo-400/80">Semantic reasoning & contextual analysis</p>
            </div>
          </div>
          
          <div className="p-6">
            <div className="prose prose-sm prose-invert max-w-none text-muted-foreground">
              {/* Executive Summary */}
              {execSummary && execSummary !== 'N/A' && (
                <p className="text-sm leading-relaxed mb-4">
                  {execSummary}
                </p>
              )}

              {!state?.investigation ? (
                <p className="text-sm leading-relaxed text-muted-foreground">No investigation details available.</p>
              ) : typeof state.investigation === 'string' ? (
                <p className="text-sm leading-relaxed mb-4">{state.investigation}</p>
              ) : (
                <>
                  {state.investigation.executive_summary && state.investigation.executive_summary !== execSummary && (
                    <p className="text-sm leading-relaxed mb-4">
                      {state.investigation.executive_summary}
                    </p>
                  )}

                  {state.investigation.detected_anomalies && Array.isArray(state.investigation.detected_anomalies) && state.investigation.detected_anomalies.length > 0 && (
                    <div className="mb-4">
                      <span className="text-sm font-semibold text-foreground">Key Anomalies:</span>
                      <ul className="space-y-1 mt-1.5 list-disc pl-5">
                        {state.investigation.detected_anomalies.map((anomaly: string, idx: number) => (
                          <li key={idx} className="text-sm leading-relaxed">
                            {anomaly}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {state.investigation.risk_analysis && (
                    <p className="text-sm leading-relaxed mb-4">
                      <strong className="text-foreground">Risk Analysis:</strong> {state.investigation.risk_analysis}
                    </p>
                  )}

                  {state.investigation.possible_causes && (
                    <p className="text-sm leading-relaxed mb-4">
                      <strong className="text-foreground">Possible Causes:</strong> {state.investigation.possible_causes}
                    </p>
                  )}

                  {(state.investigation.recommended_action || state.investigation.audit_notes) && (
                    <div className={cn("rounded-lg border p-4 flex gap-3", recStyle.box)}>
                      <Info className={cn("h-5 w-5 shrink-0 mt-0.5", recStyle.iconColor)} />
                      <div>
                        <p className={cn("text-sm font-bold mb-1", recStyle.text)}>
                          Recommendation: {state.investigation.recommended_action ?? 'N/A'}
                        </p>
                        {state.investigation.audit_notes && (
                          <p className={cn("text-xs leading-relaxed", recStyle.text)}>
                            {state.investigation.audit_notes}
                          </p>
                        )}
                      </div>
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        </motion.div>
      </div>

    </motion.div>
  )
}
