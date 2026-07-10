import { useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { analyzeInvoice } from "@/services/upload";
import { useAnalysisStore } from "@/hooks/useAnalysisStore";
import { motion } from 'framer-motion'
import type { Variants } from 'framer-motion'
import {
  CloudUpload,
  FileText,
  CheckCircle2,
  ScanLine,
  Network,
  Sparkles,
  FileCheck,
  BrainCircuit,
  Bot,
  ArrowDown,
  X,
  FileUp,
  Clock,
  MoreHorizontal,
  AlertTriangle
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'

// ── Placeholder Data ────────────────────────────────────────────────────────

const PIPELINE_STEPS = [
  { id: 1, title: 'OCR Extraction', icon: ScanLine, color: 'text-blue-400', bg: 'bg-blue-400/10', ring: 'ring-blue-400/20' },
  { id: 2, title: 'Random Forest Detection', icon: Network, color: 'text-amber-400', bg: 'bg-amber-400/10', ring: 'ring-amber-400/20' },
  { id: 3, title: 'Gemini AI Analysis', icon: Sparkles, color: 'text-indigo-400', bg: 'bg-indigo-400/10', ring: 'ring-indigo-400/20' },
  { id: 4, title: 'Investigation Report', icon: FileCheck, color: 'text-emerald-400', bg: 'bg-emerald-400/10', ring: 'ring-emerald-400/20' },
]

const INFO_CARDS = [
  { title: 'OCR', icon: ScanLine, desc: 'Optical Character Recognition extracts structured text and key-value pairs from scanned invoices.', color: 'text-blue-400' },
  { title: 'Machine Learning', icon: BrainCircuit, desc: 'Random Forest algorithms detect statistical anomalies in vendor behavior and pricing.', color: 'text-amber-400' },
  { title: 'Gemini LLM', icon: Bot, desc: 'Advanced language model analyzes semantic context for sophisticated fraud patterns.', color: 'text-indigo-400' },
]

const RECENT_UPLOADS = [
  { id: 'INV-2026-092.pdf', vendor: 'Acme Corp', date: '2026-07-09 14:30', status: 'Analyzed' },
  { id: 'INV-2026-091.jpg', vendor: 'Globex Inc', date: '2026-07-09 13:15', status: 'Processing' },
  { id: 'INV-2026-090.png', vendor: 'Soylent Corp', date: '2026-07-09 11:45', status: 'Analyzed' },
  { id: 'INV-2026-089.pdf', vendor: 'Initech', date: '2026-07-08 16:20', status: 'Failed' },
]

const SUPPORTED_FORMATS = ['PDF', 'PNG', 'JPG', 'JPEG']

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

const pulseVariants: Variants = {
  initial: { opacity: 0.5, scale: 1 },
  animate: { 
    opacity: [0.5, 1, 0.5], 
    scale: [1, 1.05, 1],
    transition: { repeat: Infinity, duration: 2, ease: "easeInOut" }
  }
}

// ── Helper Components ───────────────────────────────────────────────────────

function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, { color: string; icon: any }> = {
    'Processing': { color: 'text-amber-400', icon: Clock },
    'Analyzed': { color: 'text-emerald-400', icon: CheckCircle2 },
    'Failed': { color: 'text-rose-400', icon: AlertTriangle },
  }
  const config = styles[status] || { color: 'text-muted-foreground', icon: Clock }
  const Icon = config.icon

  return (
    <div className="flex items-center gap-1.5">
      <Icon className={cn('h-3.5 w-3.5', config.color)} />
      <span className="text-xs text-muted-foreground">{status}</span>
    </div>
  )
}

/**
 * UploadPage
 */
export function UploadPage() {
  const navigate = useNavigate();
  const { setLatestAnalysis } = useAnalysisStore();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const [loading, setLoading] = useState(false);

  const [progress, setProgress] = useState(0);

  const fileInputRef = useRef<HTMLInputElement>(null);

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return "0 Bytes";
    const k = 1024;
    const sizes = ["Bytes", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + " " + sizes[i];
  };

  const handleAnalyze = async () => {
    console.log(selectedFile);
    if (!selectedFile) return;
    setLoading(true);
    setProgress(0);
    try {
      console.log("Calling analyzeInvoice");
      const response = await analyzeInvoice(selectedFile, (progressVal) => {
        setProgress(progressVal);
      });
      console.log("Response received");
      setLatestAnalysis(response);
      navigate("/investigation", {
        state: response,
      });
    } catch (error) {
      console.error("Upload failed", error);
      alert(error instanceof Error ? error.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <motion.div
      className="mx-auto max-w-7xl space-y-8"
      variants={containerVariants}
      initial="hidden"
      animate="show"
    >
      {/* ── Hero Section ────────────────────────────────────────────── */}
      <motion.div variants={itemVariants} className="flex flex-col gap-1">
        <h1 className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
          Upload Invoice
        </h1>
        <p className="text-sm text-muted-foreground">
          Upload invoices for OCR extraction, AI fraud detection and investigation.
        </p>
      </motion.div>

      {/* ── Main Layout: Dropzone & Pipeline ────────────────────────── */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        
        {/* Left Column (Span 2): Upload Zone & Selected File */}
        <motion.div variants={itemVariants} className="flex flex-col gap-6 lg:col-span-2">
          
          {/* Drag and Drop Zone */}
          <div
            onClick={() => fileInputRef.current?.click()}
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              e.preventDefault();
              const file = e.dataTransfer.files?.[0];
              if (file) {
                setSelectedFile(file);
              }
            }}
            className={cn(
              'group relative flex flex-col items-center justify-center overflow-hidden rounded-xl',
              'border-2 border-dashed border-border bg-card/30 p-12 text-center',
              'transition-all hover:border-primary/50 hover:bg-card/50 cursor-pointer'
            )}
          >
            {/* Hidden File Input */}
            <input
              type="file"
              ref={fileInputRef}
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) {
                  setSelectedFile(file);
                }
              }}
              style={{ display: "none" }}
              accept={SUPPORTED_FORMATS.map((f) => `.${f.toLowerCase()}`).join(",")}
            />
            {/* Background Glow */}
            <div className="absolute inset-0 bg-primary/5 opacity-0 transition-opacity group-hover:opacity-100" />
            
            <div className="relative mb-5 flex h-16 w-16 items-center justify-center rounded-full bg-primary/10 text-primary ring-1 ring-primary/20 transition-transform group-hover:scale-110">
              <CloudUpload className="h-8 w-8" />
            </div>
            
            <h3 className="text-lg font-semibold text-foreground">Drag & Drop your invoice here</h3>
            <p className="mt-2 mb-6 text-sm text-muted-foreground">
              or click to browse from your computer
            </p>
            
            <Button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                fileInputRef.current?.click();
              }}
              className="relative z-10 gap-2 px-8 shadow-lg shadow-primary/20 transition-all hover:shadow-primary/40"
            >
              <FileUp className="h-4 w-4" />
              Browse Files
            </Button>
            
            <div className="mt-8 flex flex-wrap justify-center gap-2">
              <span className="text-xs text-muted-foreground">Supported formats:</span>
              {SUPPORTED_FORMATS.map(fmt => (
                <span
                  key={fmt}
                  className="rounded-md border border-border bg-background px-2 py-0.5 text-[10px] font-medium text-muted-foreground"
                >
                  {fmt}
                </span>
              ))}
            </div>
          </div>

          {/* Selected File Preview (Placeholder State) */}
          {selectedFile && (
            <div className="rounded-xl border border-border bg-card p-4 shadow-sm">
              <h3 className="mb-3 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                Selected File
              </h3>
              <div className="flex items-center justify-between rounded-lg border border-primary/20 bg-primary/5 p-4">
                <div className="flex items-center gap-4">
                  <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-primary/20 text-primary">
                    <FileText className="h-5 w-5" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-foreground">{selectedFile.name}</p>
                    <div className="mt-1 flex items-center gap-2 text-xs text-muted-foreground">
                      <span>{formatFileSize(selectedFile.size)}</span>
                      <span className="h-1 w-1 rounded-full bg-border" />
                      <span>{selectedFile.type || "Unknown Type"}</span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-400">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    Ready for Analysis
                  </span>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      setSelectedFile(null);
                      if (fileInputRef.current) {
                        fileInputRef.current.value = "";
                      }
                    }}
                    className="text-muted-foreground hover:text-foreground transition-colors"
                    aria-label="Remove file"
                  >
                    <X className="h-4 w-4" />
                  </button>
                </div>
              </div>
              
              <div className="mt-4 flex justify-end">
                <Button
                  size="lg"
                  onClick={() => {
                    console.log("Button clicked");
                    handleAnalyze();
                  }}
                  disabled={loading}
                  className="w-full sm:w-auto gap-2 bg-primary hover:bg-primary/90 text-primary-foreground shadow-lg shadow-primary/25 transition-all hover:shadow-primary/40 group"
                >
                  <Sparkles className="h-4 w-4 transition-transform group-hover:scale-110" />
                  {loading ? `Uploading... ${progress}%` : "Upload & Analyze"}
                </Button>
              </div>
            </div>
          )}
          
        </motion.div>

        {/* Right Column (Span 1): AI Processing Pipeline */}
        <motion.div variants={itemVariants} className="flex flex-col rounded-xl border border-border bg-card shadow-sm p-6">
          <div className="mb-6">
            <h2 className="text-base font-semibold text-foreground">AI Processing Pipeline</h2>
            <p className="text-xs text-muted-foreground mt-1">Intelligent extraction & verification</p>
          </div>
          
          <div className="flex-1 relative pl-2">
            {PIPELINE_STEPS.map((step, idx) => (
              <div key={step.id} className="relative mb-6 last:mb-0">
                {/* Connector Line/Arrow */}
                {idx < PIPELINE_STEPS.length - 1 && (
                  <div className="absolute left-5 top-12 bottom-[-24px] w-0.5 bg-border flex flex-col items-center justify-center">
                     <ArrowDown className="h-3 w-3 text-muted-foreground absolute top-1/2 -translate-y-1/2 bg-card rounded-full" />
                  </div>
                )}
                
                <div className="flex items-center gap-4 relative z-10 bg-card py-1">
                  <motion.div 
                    variants={pulseVariants}
                    initial="initial"
                    animate="animate"
                    className={cn('flex h-10 w-10 shrink-0 items-center justify-center rounded-xl ring-1 shadow-inner', step.bg, step.ring)}
                  >
                    <step.icon className={cn('h-5 w-5', step.color)} />
                  </motion.div>
                  <div>
                    <p className="text-sm font-semibold text-foreground">{step.title}</p>
                    <p className="text-xs text-muted-foreground">Step {step.id}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* ── Information Cards ─────────────────────────────────────────── */}
      <motion.div variants={itemVariants} className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        {INFO_CARDS.map(card => (
          <div key={card.title} className="rounded-xl border border-border bg-card p-5 transition-colors hover:border-primary/30 hover:bg-card/80 group">
            <div className={cn('mb-3 flex h-10 w-10 items-center justify-center rounded-lg bg-background ring-1 ring-border group-hover:ring-primary/30 transition-all')}>
              <card.icon className={cn('h-5 w-5', card.color)} />
            </div>
            <h3 className="text-sm font-semibold text-foreground">{card.title}</h3>
            <p className="mt-1.5 text-xs leading-relaxed text-muted-foreground">{card.desc}</p>
          </div>
        ))}
      </motion.div>

      {/* ── Recent Uploads Table ──────────────────────────────────────── */}
      <motion.div variants={itemVariants} className="rounded-xl border border-border bg-card shadow-sm overflow-hidden">
        <div className="flex items-center justify-between border-b border-border p-5">
          <div>
            <h2 className="text-base font-semibold text-foreground">Recent Uploads</h2>
            <p className="text-xs text-muted-foreground">History of ingested invoices and their analysis status</p>
          </div>
          <button className="text-xs font-medium text-primary hover:text-primary/80 transition-colors">
            View all
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm whitespace-nowrap">
            <thead className="bg-muted/30 text-xs uppercase text-muted-foreground">
              <tr>
                <th className="px-5 py-4 font-medium">Invoice</th>
                <th className="px-5 py-4 font-medium">Vendor</th>
                <th className="px-5 py-4 font-medium">Upload Date</th>
                <th className="px-5 py-4 font-medium">Status</th>
                <th className="px-5 py-4 text-right font-medium">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/50">
              {RECENT_UPLOADS.map((upload, idx) => (
                <tr key={idx} className="transition-colors hover:bg-muted/20">
                  <td className="px-5 py-4 font-medium text-foreground flex items-center gap-2">
                    <FileText className="h-4 w-4 text-muted-foreground" />
                    {upload.id}
                  </td>
                  <td className="px-5 py-4 text-muted-foreground">{upload.vendor}</td>
                  <td className="px-5 py-4 text-muted-foreground">{upload.date}</td>
                  <td className="px-5 py-4">
                    <StatusBadge status={upload.status} />
                  </td>
                  <td className="px-5 py-4 text-right">
                    <button 
                      className="rounded-md p-1.5 text-muted-foreground hover:bg-muted hover:text-foreground transition-colors"
                      aria-label="More actions"
                    >
                      <MoreHorizontal className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </motion.div>

    </motion.div>
  )
}
