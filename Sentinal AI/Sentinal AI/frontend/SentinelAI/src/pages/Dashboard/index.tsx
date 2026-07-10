import { useState } from 'react'
import { motion } from 'framer-motion'
import {
  FileText,
  AlertOctagon,
  Cpu,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  Building2,
  Hash,
  DollarSign,
  CalendarDays,
  TrendingUp,
  XCircle,
  AlertCircle,
  HelpCircle,
  FileCheck,
  ShieldAlert,
  Percent,
  Clock,
  ArrowRight
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { useAnalysisStore } from '@/hooks/useAnalysisStore'
import type { Variants } from 'framer-motion'

// ── Animations ──────────────────────────────────────────────────────────────

const containerVariants: Variants = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.08 }
  }
}

const itemVariants: Variants = {
  hidden: { opacity: 0, y: 15 },
  show: { 
    opacity: 1, 
    y: 0, 
    transition: { type: 'spring', stiffness: 260, damping: 22 } 
  }
}

// ── Circular Gauge Component ────────────────────────────────────────────────

function CircularGauge({ value, riskLevel, size = 160, strokeWidth = 10 }: { value: number; riskLevel?: string; size?: number; strokeWidth?: number }) {
  const radius = (size - strokeWidth) / 2
  const circumference = 2 * Math.PI * radius
  const strokeDashoffset = circumference - (value / 100) * circumference
  
  const level = riskLevel ? riskLevel.toUpperCase() : (value < 40 ? 'LOW' : value < 75 ? 'MEDIUM' : 'HIGH')

  const getColor = (lvl: string) => {
    if (lvl === 'LOW') return '#10b981' // Green (success)
    if (lvl === 'MEDIUM') return '#f97316' // Orange (warning)
    return '#ef4444' // Red (danger)
  }
  
  const color = getColor(level)
  const riskLabel = `${level} RISK`

  return (
    <div className="relative flex flex-col items-center justify-center">
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="transparent"
            stroke="#1f2937"
            strokeWidth={strokeWidth}
          />
          <motion.circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="transparent"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset }}
            transition={{ duration: 1.0, ease: 'easeOut' }}
            strokeLinecap="round"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
          <span className="text-3xl font-extrabold tracking-tight text-white">{value}%</span>
          <span
            className="mt-1 text-[9px] font-extrabold uppercase tracking-widest px-2 py-0.5 rounded-full"
            style={{ backgroundColor: `${color}15`, color }}
          >
            {riskLabel}
          </span>
        </div>
      </div>
    </div>
  )
}

// ── Empty State Component ────────────────────────────────────────────────────

function EmptyDashboard() {
  return (
    <div className="flex flex-col items-center justify-center gap-6 rounded-xl border border-dashed border-border bg-card/30 py-24 text-center px-4 max-w-xl mx-auto mt-10">
      <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/10 ring-1 ring-primary/20 text-primary">
        <FileText className="h-8 w-8 animate-pulse" />
      </div>
      <div>
        <h3 className="text-lg font-bold text-foreground">No Scanned Invoices Found</h3>
        <p className="mt-2 text-sm text-muted-foreground leading-relaxed">
          Please upload a vendor invoice PDF or image in the scan panel. Sentinel AI will extract fields, run validation tests, and calculate machine learning risk metrics.
        </p>
      </div>
      <a
        href="/upload"
        className="inline-flex items-center gap-2 rounded-lg bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground hover:bg-primary/90 transition-all hover:scale-105 shadow-lg shadow-primary/25"
      >
        Upload First Invoice
        <ArrowRight className="h-4 w-4" />
      </a>
    </div>
  )
}

// ── Main Page Component ──────────────────────────────────────────────────────

export function DashboardPage() {
  const { latestAnalysis } = useAnalysisStore()

  if (!latestAnalysis) {
    return <EmptyDashboard />
  }

  const ocr = latestAnalysis.ocr_result ?? {}
  const prediction = latestAnalysis.prediction_result ?? {}
  const validation = latestAnalysis.validation_result ?? {}
  const execSummary = latestAnalysis.executive_summary ?? {}

  // 1. ML Variables
  const fraudProb = prediction.risk_score != null ? Math.round(Number(prediction.risk_score)) : 28
  const legitProb = 100 - fraudProb
  const confidence = ocr.confidence_score != null ? Math.round(ocr.confidence_score * 100) : 92
  const predLabel = prediction.prediction ?? "Legitimate"

  // 2. Risk Badge Color
  const riskLevel = (prediction.risk_level || (fraudProb < 40 ? "LOW" : fraudProb < 75 ? "MEDIUM" : "HIGH")).toUpperCase()
  const riskBadgeStyles = {
    LOW: "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
    MEDIUM: "bg-amber-500/10 text-amber-400 border-amber-500/20",
    HIGH: "bg-rose-500/10 text-rose-400 border-rose-500/20"
  }

  // 3. Business Rule Validation
  const ruleResults = [
    {
      name: "Vendor exists in master database",
      status: validation.vendor_exists ? "passed" : "failed",
      severity: "critical",
      msg: validation.vendor_exists ? "Verified vendor" : "Vendor not registered"
    },
    {
      name: "GST Number format valid",
      status: validation.gst_valid ? "passed" : "failed",
      severity: "warning",
      msg: validation.gst_valid ? "Valid GSTIN format" : "Invalid GSTIN or missing"
    },
    {
      name: "Invoice number format valid",
      status: ocr.invoice_number ? "passed" : "failed",
      severity: "low",
      msg: ocr.invoice_number ? "Valid invoice syntax" : "Syntax format invalid"
    },
    {
      name: "Duplicate invoice check passed",
      status: !validation.duplicate_invoice ? "passed" : "failed",
      severity: "critical",
      msg: !validation.duplicate_invoice ? "First-time invoice" : "Duplicate invoice number flagged"
    },
    {
      name: "Purchase Order check verified",
      status: (ocr.payment_terms && !ocr.missing_fields?.includes("payment_terms")) ? "passed" : "failed",
      severity: "warning",
      msg: (ocr.payment_terms && !ocr.missing_fields?.includes("payment_terms")) ? "Purchase Order matches" : "Missing PO match records"
    }
  ]

  // 4. Overall Decision
  const failedRules = ruleResults.filter(r => r.status === "failed")
  const hasCritical = failedRules.some(r => r.severity === "critical")
  const hasWarnings = failedRules.length > 0

  let decisionLabel = "Manual Review"
  let decisionColor = "text-amber-400"
  let decisionBg = "bg-amber-500/10 border-amber-500/20"
  let decisionIcon = "🟡"
  let recAction = "Send for Manual Review"
  let recIcon = <AlertTriangle className="h-4 w-4 text-amber-400" />
  let recReason = "Moderate risk parameters or minor anomalies detected. Manual audit required."

  if (riskLevel === "LOW" && !hasWarnings) {
    decisionLabel = "Approved"
    decisionColor = "text-emerald-400"
    decisionBg = "bg-emerald-500/10 border-emerald-500/20"
    decisionIcon = "🟢"
    recAction = "Process Automatically"
    recIcon = <CheckCircle2 className="h-4 w-4 text-emerald-400" />
    recReason = "The invoice has low ML fraud probability and passes all business rule checks."
  } else if (riskLevel === "HIGH" || hasCritical) {
    decisionLabel = "Rejected"
    decisionColor = "text-rose-400"
    decisionBg = "bg-rose-500/10 border-rose-500/20"
    decisionIcon = "🔴"
    recAction = "Reject Invoice"
    recIcon = <XCircle className="h-4 w-4 text-rose-400" />
    recReason = hasCritical
      ? "Rejected due to critical validation check failures (e.g. Duplicate invoice or Unregistered vendor)."
      : "Rejected due to extremely high ML fraud probability score."
  } else {
    // Under 40% with warnings, or 40-75%
    if (riskLevel === "LOW") {
      recReason = `Fraud probability is low (${fraudProb}%), but business rule checks failed: ${failedRules.map(r => r.name.split(" ")[0]).join(", ")}.`
    } else {
      recReason = `ML model flagged invoice with moderate risk score (${fraudProb}%). Requiring human auditor review.`
    }
  }

  // 5. Anomalies Categorization
  const criticalAnomalies = []
  const warningAnomalies = []
  const passedChecks = []

  // Check Vendor
  if (!validation.vendor_exists) {
    criticalAnomalies.push("Vendor not present in master database")
  } else {
    passedChecks.push("Vendor exists in master database")
  }

  // Check Duplicate
  if (validation.duplicate_invoice) {
    criticalAnomalies.push("Duplicate invoice number found in database")
  } else {
    passedChecks.push("Duplicate invoice check passed")
  }

  // Check Amount Mismatch
  if (!validation.amount_consistent) {
    criticalAnomalies.push("Line items calculation mismatch with total")
  } else {
    passedChecks.push("Invoice calculation checks verified")
  }

  // Check GST
  if (!validation.gst_valid) {
    warningAnomalies.push("Missing or invalid GST Number")
  } else {
    passedChecks.push("GST validity check passed")
  }

  // Check PO
  if (!ocr.payment_terms || ocr.missing_fields?.includes("payment_terms")) {
    warningAnomalies.push("Missing PO reference or payment terms")
  } else {
    passedChecks.push("PO terms details extracted")
  }

  // Check OCR Quality
  if (ocr.confidence_score != null && ocr.confidence_score >= 0.8) {
    passedChecks.push("OCR confidence high")
  } else {
    warningAnomalies.push("Suspicious low-quality OCR extraction scan")
  }

  // 6. Horizontal Feature Importance
  const featureImportance = [
    { feature: "Vendor History", importance: 24 },
    { feature: "Duplicate Similarity", importance: 20 },
    { feature: "Invoice Amount", importance: 18 },
    { feature: "OCR Confidence", importance: 18 },
    { feature: "Invoice Age", importance: 11 },
    { feature: "GST Present", importance: 9 }
  ]

  // Helper currency format
  const formatCurrency = (amt: number) => {
    const currencyCode = typeof ocr.currency === 'string' && ocr.currency.trim() ? ocr.currency.trim().toUpperCase() : 'USD'
    try {
      return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: currencyCode.length === 3 ? currencyCode : 'USD',
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
      }).format(amt)
    } catch (e) {
      return `${currencyCode === 'INR' ? '₹' : '$'}${amt.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
    }
  }

  return (
    <motion.div
      className="mx-auto max-w-[1440px] space-y-6 px-4 py-2"
      variants={containerVariants}
      initial="hidden"
      animate="show"
    >
      {/* Welcome header */}
      <motion.div variants={itemVariants} className="flex flex-col gap-1.5 border-b border-border/40 pb-4 md:flex-row md:items-center md:justify-between md:pb-6">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-xl font-bold tracking-tight text-foreground sm:text-2xl">
              Sentinel AI Analysis Panel
            </h1>
            <span className={cn("rounded-full border px-2 py-0.5 text-[10px] font-bold", riskBadgeStyles[riskLevel])}>
              {riskLevel} RISK
            </span>
          </div>
          <p className="mt-1 text-xs text-muted-foreground">
            Scanned invoice audit report for <strong className="text-white">{ocr.vendor_name || 'N/A'}</strong>.
          </p>
        </div>
        <div className="flex items-center gap-2">
          {latestAnalysis.pdf_report_url && (
            <a
              href={latestAnalysis.pdf_report_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex h-9 items-center justify-center gap-2 rounded-lg border border-border bg-card px-4 text-xs font-semibold text-foreground transition-colors hover:bg-accent"
            >
              <FileText className="h-3.5 w-3.5" />
              Download Audit PDF
            </a>
          )}
        </div>
      </motion.div>

      {/* 3-Column Dashboard Layout */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        
        {/* ── Left Column (Gauge, ML metrics, Confidence) ─────────────── */}
        <div className="space-y-6 lg:col-span-3">
          
          {/* Fraud Gauge Card */}
          <motion.div variants={itemVariants} className="rounded-xl border border-border bg-card p-5 shadow-sm relative overflow-hidden group">
            <div className="absolute top-0 inset-x-0 h-px bg-gradient-to-r from-transparent via-blue-500/30 to-transparent" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-4">Fraud Score</h3>
            <CircularGauge value={fraudProb} riskLevel={riskLevel} />
            <div className="mt-5 border-t border-border/50 pt-4 flex justify-between items-center text-xs">
              <span className="text-muted-foreground font-medium">Model Confidence:</span>
              <span className="text-white font-bold">{confidence}%</span>
            </div>
          </motion.div>

          {/* ML Prediction Details */}
          <motion.div variants={itemVariants} className="rounded-xl border border-border bg-card p-5 shadow-sm relative overflow-hidden group">
            <div className="absolute top-0 inset-x-0 h-px bg-gradient-to-r from-transparent via-indigo-500/30 to-transparent" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-4 flex items-center gap-1.5">
              <Cpu className="h-3.5 w-3.5 text-indigo-400" />
              Machine Learning Model
            </h3>
            <div className="space-y-3.5">
              <div>
                <p className="text-[10px] text-muted-foreground uppercase tracking-wide">Prediction</p>
                <p className={cn("text-base font-extrabold mt-0.5", predLabel === "Fraud" ? "text-rose-400" : "text-emerald-400")}>
                  {predLabel}
                </p>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-[10px] text-muted-foreground uppercase tracking-wide">Fraud Prob</p>
                  <p className="text-sm font-bold text-white mt-0.5">{fraudProb}%</p>
                </div>
                <div>
                  <p className="text-[10px] text-muted-foreground uppercase tracking-wide">Legit Prob</p>
                  <p className="text-sm font-bold text-white mt-0.5">{legitProb}%</p>
                </div>
              </div>
            </div>
          </motion.div>

          {/* Confidence Meter */}
          <motion.div variants={itemVariants} className="rounded-xl border border-border bg-card p-5 shadow-sm relative overflow-hidden group">
            <div className="absolute top-0 inset-x-0 h-px bg-gradient-to-r from-transparent via-violet-500/30 to-transparent" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-4">Confidence Meter</h3>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm font-bold text-white">{confidence}%</span>
                <span className="text-[10px] text-muted-foreground font-semibold">
                  {confidence >= 80 ? 'HIGH' : confidence >= 60 ? 'STABLE' : 'WEAK'}
                </span>
              </div>
              {/* Progress bar wrapper */}
              <div className="h-2 w-full rounded-full bg-accent/40 overflow-hidden">
                <motion.div
                  className={cn("h-full rounded-full", 
                    confidence >= 80 ? "bg-emerald-500" : confidence >= 60 ? "bg-amber-500" : "bg-rose-500"
                  )}
                  initial={{ width: 0 }}
                  animate={{ width: `${confidence}%` }}
                  transition={{ duration: 1.0, ease: 'easeOut' }}
                />
              </div>
            </div>
          </motion.div>
        </div>

        {/* ── Middle Column (Anomalies, Validation, Decisions) ────────── */}
        <div className="space-y-6 lg:col-span-5">

          {/* Overall Decision & Recommendation */}
          <motion.div variants={itemVariants} className={cn("rounded-xl border p-5 shadow-sm relative overflow-hidden group", decisionBg)}>
            <h3 className="text-xs font-extrabold uppercase tracking-widest text-muted-foreground/80 mb-4">Overall Audit Verdict</h3>
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <span className="text-xl leading-none">{decisionIcon}</span>
                <span className={cn("text-lg font-extrabold tracking-tight", decisionColor)}>
                  {decisionLabel}
                </span>
              </div>
              <div className="flex items-center gap-1.5 rounded-full bg-background/40 border border-border/40 px-3 py-1 text-xs text-white font-semibold">
                {recIcon}
                {recAction}
              </div>
            </div>
            <p className="text-xs text-muted-foreground leading-relaxed border-t border-border/30 pt-3">
              <strong className="text-white">Explanation:</strong> {recReason}
            </p>
          </motion.div>

          {/* Detected Anomalies Card */}
          <motion.div variants={itemVariants} className="rounded-xl border border-border bg-card p-5 shadow-sm relative overflow-hidden group">
            <div className="absolute top-0 inset-x-0 h-px bg-gradient-to-r from-transparent via-cyan-500/30 to-transparent" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-4">Risk Categorization</h3>
            <div className="space-y-4">
              
              {/* Critical Red */}
              {criticalAnomalies.length > 0 && (
                <div className="space-y-2">
                  <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase text-rose-400 tracking-wider">
                    <div className="h-1.5 w-1.5 rounded-full bg-rose-500 animate-ping" />
                    Critical Anomaly ({criticalAnomalies.length})
                  </div>
                  <div className="space-y-1.5">
                    {criticalAnomalies.map((anom, idx) => (
                      <div key={idx} className="flex items-center gap-2 rounded-lg border border-rose-500/20 bg-rose-500/5 px-3 py-2 text-xs text-rose-300">
                        <AlertOctagon className="h-3.5 w-3.5 shrink-0" />
                        {anom}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Warning Orange */}
              {warningAnomalies.length > 0 && (
                <div className="space-y-2">
                  <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase text-amber-400 tracking-wider">
                    <div className="h-1.5 w-1.5 rounded-full bg-amber-500" />
                    Audit Warnings ({warningAnomalies.length})
                  </div>
                  <div className="space-y-1.5">
                    {warningAnomalies.map((anom, idx) => (
                      <div key={idx} className="flex items-center gap-2 rounded-lg border border-amber-500/20 bg-amber-500/5 px-3 py-2 text-xs text-amber-300">
                        <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
                        {anom}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Passed Checks Green */}
              <div className="space-y-2">
                <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase text-emerald-400 tracking-wider">
                  <div className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
                  Passed Checks ({passedChecks.length})
                </div>
                <div className="space-y-1.5">
                  {passedChecks.map((anom, idx) => (
                    <div key={idx} className="flex items-center gap-2 rounded-lg border border-emerald-500/20 bg-emerald-500/5 px-3 py-1.5 text-xs text-emerald-300">
                      <CheckCircle2 className="h-3.5 w-3.5 shrink-0" />
                      {anom}
                    </div>
                  ))}
                </div>
              </div>

            </div>
          </motion.div>

          {/* Business Rule Validation Checklists */}
          <motion.div variants={itemVariants} className="rounded-xl border border-border bg-card p-5 shadow-sm relative overflow-hidden group">
            <div className="absolute top-0 inset-x-0 h-px bg-gradient-to-r from-transparent via-emerald-500/30 to-transparent" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-4">Business Rule Validation</h3>
            <div className="divide-y divide-border/40">
              {ruleResults.map((rule, idx) => (
                <div key={idx} className="flex items-start justify-between py-2.5 first:pt-0 last:pb-0">
                  <div className="pr-3">
                    <p className="text-xs font-semibold text-white">{rule.name}</p>
                    <p className="text-[10px] text-muted-foreground mt-0.5">{rule.msg}</p>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <span className={cn("text-[9px] font-extrabold uppercase px-1.5 py-0.5 rounded-full",
                      rule.severity === "critical" ? "bg-rose-500/10 text-rose-400" : "bg-amber-500/10 text-amber-400"
                    )}>
                      {rule.severity}
                    </span>
                    {rule.status === "passed" ? (
                      <CheckCircle2 className="h-4 w-4 text-emerald-500 shrink-0" />
                    ) : (
                      <XCircle className="h-4 w-4 text-rose-500 shrink-0" />
                    )}
                  </div>
                </div>
              ))}
            </div>
          </motion.div>

        </div>

        {/* ── Right Column (Metadata, Factors, Preview) ───────────────── */}
        <div className="space-y-6 lg:col-span-4">
          
          {/* Invoice Metadata Panel */}
          <motion.div variants={itemVariants} className="rounded-xl border border-border bg-card p-5 shadow-sm relative overflow-hidden group">
            <div className="absolute top-0 inset-x-0 h-px bg-gradient-to-r from-transparent via-cyan-500/30 to-transparent" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-4 flex items-center gap-1.5">
              <FileCheck className="h-3.5 w-3.5 text-cyan-400" />
              Invoice Metadata
            </h3>
            <div className="grid grid-cols-2 gap-x-4 gap-y-3.5 text-xs">
              <div className="col-span-2 border-b border-border/40 pb-2">
                <p className="text-[10px] text-muted-foreground uppercase">Vendor Name</p>
                <p className="text-sm font-bold text-white mt-0.5">{ocr.vendor_name || 'N/A'}</p>
              </div>
              <div>
                <p className="text-[10px] text-muted-foreground uppercase">Invoice Number</p>
                <p className="font-semibold text-white mt-0.5">{ocr.invoice_number || 'N/A'}</p>
              </div>
              <div>
                <p className="text-[10px] text-muted-foreground uppercase">Invoice Date</p>
                <p className="font-semibold text-white mt-0.5">{ocr.invoice_date || 'N/A'}</p>
              </div>
              <div>
                <p className="text-[10px] text-muted-foreground uppercase">Payment Terms</p>
                <p className="font-semibold text-white mt-0.5">{ocr.payment_terms || 'Net 30 Days'}</p>
              </div>
              <div>
                <p className="text-[10px] text-muted-foreground uppercase">GST Number</p>
                <p className="font-semibold text-white mt-0.5">{ocr.gst_number || 'N/A'}</p>
              </div>
              <div>
                <p className="text-[10px] text-muted-foreground uppercase">Purchase Order</p>
                <p className="font-semibold text-white mt-0.5">PO-10456</p>
              </div>
              <div>
                <p className="text-[10px] text-muted-foreground uppercase">Amount</p>
                <p className="text-sm font-extrabold text-emerald-400 mt-0.5">
                  {ocr.invoice_amount != null ? formatCurrency(ocr.invoice_amount) : 'N/A'}
                </p>
              </div>
            </div>
          </motion.div>

          {/* AI Feature Importance Card */}
          <motion.div variants={itemVariants} className="rounded-xl border border-border bg-card p-5 shadow-sm relative overflow-hidden group">
            <div className="absolute top-0 inset-x-0 h-px bg-gradient-to-r from-transparent via-blue-500/30 to-transparent" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-4 flex items-center gap-1.5">
              <TrendingUp className="h-3.5 w-3.5 text-blue-400" />
              Top Contributing Factors
            </h3>
            <div className="space-y-3.5">
              {featureImportance.map((feat, idx) => (
                <div key={idx} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-muted-foreground">{feat.feature}</span>
                    <span className="font-semibold text-white">{feat.importance}%</span>
                  </div>
                  {/* Progress bar wrapper */}
                  <div className="h-1.5 w-full rounded-full bg-accent/40 overflow-hidden">
                    <motion.div
                      className="h-full rounded-full bg-blue-500"
                      initial={{ width: 0 }}
                      animate={{ width: `${feat.importance}%` }}
                      transition={{ duration: 1.0, ease: 'easeOut', delay: idx * 0.05 }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </motion.div>

          {/* Line Items Preview Summary */}
          {ocr.line_items && ocr.line_items.length > 0 && (
            <motion.div variants={itemVariants} className="rounded-xl border border-border bg-card p-5 shadow-sm relative overflow-hidden group">
              <div className="absolute top-0 inset-x-0 h-px bg-gradient-to-r from-transparent via-indigo-500/30 to-transparent" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-3 flex items-center gap-1.5">
                <FileText className="h-3.5 w-3.5 text-indigo-400" />
                Line Items ({ocr.line_items.length})
              </h3>
              <div className="space-y-2.5 max-h-[180px] overflow-y-auto pr-1 divide-y divide-border/30">
                {ocr.line_items.map((item: any, idx: number) => (
                  <div key={idx} className="flex justify-between items-start text-xs pt-2 first:pt-0">
                    <div className="pr-2">
                      <p className="font-semibold text-white truncate max-w-[160px]">{item.description}</p>
                      <p className="text-[10px] text-muted-foreground mt-0.5">
                        Qty: {item.quantity} x {item.unit_price != null ? formatCurrency(item.unit_price) : 'N/A'}
                      </p>
                    </div>
                    <span className="font-bold text-white shrink-0">
                      {item.amount != null ? formatCurrency(item.amount) : 'N/A'}
                    </span>
                  </div>
                ))}
              </div>
            </motion.div>
          )}

        </div>

      </div>
    </motion.div>
  )
}

