import { useState } from 'react'
import { motion } from 'framer-motion'
import type { Variants } from 'framer-motion'
import {
  Sparkles,
  Send,
  Lightbulb,
  ShieldAlert,
  FileSearch2,
  BarChart3,
  RotateCcw,
  User,
  Paperclip,
  Mic,
  MessageSquare,
  History,
  FileText,
  Bot,
  AlertOctagon,
  Network,
  Target
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'
import { useAnalysisStore } from '@/hooks/useAnalysisStore'
import { askCopilot } from '@/services/copilot'

// ── Placeholder Data ────────────────────────────────────────────────────────

const QUICK_PROMPTS = [
  { icon: ShieldAlert, text: 'Explain this fraud score' },
  { icon: FileText, text: 'Summarize investigation' },
  { icon: History, text: 'Compare with historical invoices' },
  { icon: Target, text: 'Show vendor risk profile' },
  { icon: BarChart3, text: 'Generate executive summary' },
  { icon: Network, text: 'Explain Random Forest prediction' },
]

const CONVERSATION_HISTORY = [
  'Invoice INV-2026-091',
  'Vendor Analysis',
  'Fraud Summary',
  'Weekly Report',
  'Duplicate Detection',
]

const SUGGESTED_QUESTIONS = [
  'Why is the fraud score high?',
  'Explain this anomaly',
  'Generate investigation summary',
  'What caused duplicate detection?',
  'Vendor payment history',
]

const CAPABILITIES = [
  { title: 'OCR Extraction', icon: FileSearch2, color: 'text-blue-400', bg: 'bg-blue-400/10', desc: 'Optical Character Recognition extracts text from scanned invoices.' },
  { title: 'Random Forest', icon: Network, color: 'text-amber-400', bg: 'bg-amber-400/10', desc: 'Tree-based ensemble learning predicts fraud probabilities.' },
  { title: 'Gemini AI', icon: Bot, color: 'text-indigo-400', bg: 'bg-indigo-400/10', desc: 'Large Language Model analyzes semantic context and generates reports.' },
]

// ── Animations ──────────────────────────────────────────────────────────────

const containerVariants: Variants = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.1 } }
}

const itemVariants: Variants = {
  hidden: { opacity: 0, y: 10 },
  show: { opacity: 1, y: 0, transition: { type: 'spring', stiffness: 300, damping: 24 } }
}

const typingVariants: Variants = {
  animate: {
    y: [0, -4, 0],
    transition: {
      duration: 0.6,
      repeat: Infinity,
      ease: 'easeInOut'
    }
  }
}

// ── Components ──────────────────────────────────────────────────────────────

export function CopilotPage() {
  const { latestAnalysis } = useAnalysisStore()
  const [messages, setMessages] = useState<Array<{ role: 'User' | 'Assistant'; content: string }>>([
    { role: 'Assistant', content: "Hello! I am your Sentinel AI Copilot. Ask me any questions about the current analyzed invoice." }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSend = async () => {
    if (!input.trim() || loading) return
    const question = input.trim()
    setInput('')
    setMessages(prev => [...prev, { role: 'User', content: question }])
    setLoading(true)
    try {
      const res = await askCopilot(question, latestAnalysis || {})
      setMessages(prev => [...prev, { role: 'Assistant', content: res.answer }])
    } catch (err) {
      console.error(err)
      setMessages(prev => [...prev, { role: 'Assistant', content: "Sorry, I'm having trouble connecting to the backend. Please ensure the backend is running." }])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <motion.div
      className="mx-auto max-w-[1500px] h-auto md:h-[calc(100vh-7rem)] flex flex-col md:flex-row gap-6 pb-6"
      variants={containerVariants}
      initial="hidden"
      animate="show"
    >
      
      {/* ── Left Sidebar (History & Stats) ──────────────────────────── */}
      <motion.div variants={itemVariants} className="w-full md:w-64 lg:w-72 flex flex-col gap-6 md:overflow-y-auto scrollbar-thin pr-1">
        
        {/* Conversation History */}
        <div className="rounded-xl border border-border bg-card shadow-sm p-4">
          <div className="flex items-center gap-2 mb-4 text-foreground">
            <History className="h-4 w-4 text-primary" />
            <h2 className="text-sm font-semibold">Previous Conversations</h2>
          </div>
          <div className="space-y-1">
            {CONVERSATION_HISTORY.map((chat, idx) => (
              <button key={idx} className="w-full flex items-center gap-2 rounded-md px-2 py-1.5 text-xs text-muted-foreground hover:bg-accent hover:text-foreground transition-colors text-left truncate">
                <MessageSquare className="h-3.5 w-3.5 shrink-0 opacity-50" />
                <span className="truncate">{chat}</span>
              </button>
            ))}
          </div>
        </div>

        {/* AI Statistics */}
        <div className="rounded-xl border border-border bg-card shadow-sm p-4">
          <h2 className="text-sm font-semibold text-foreground mb-4">AI Performance</h2>
          <div className="grid grid-cols-2 gap-3">
            <div className="rounded-lg border border-border/50 bg-background p-3 text-center">
              <p className="text-[10px] text-muted-foreground uppercase tracking-wider mb-1">Answers</p>
              <p className="text-lg font-bold text-foreground">1,402</p>
            </div>
            <div className="rounded-lg border border-border/50 bg-background p-3 text-center">
              <p className="text-[10px] text-muted-foreground uppercase tracking-wider mb-1">Reports</p>
              <p className="text-lg font-bold text-foreground">342</p>
            </div>
            <div className="rounded-lg border border-border/50 bg-background p-3 text-center">
              <p className="text-[10px] text-muted-foreground uppercase tracking-wider mb-1">Avg Time</p>
              <p className="text-lg font-bold text-foreground">1.2s</p>
            </div>
            <div className="rounded-lg border border-emerald-500/20 bg-emerald-500/5 p-3 text-center">
              <p className="text-[10px] text-emerald-400 uppercase tracking-wider mb-1">Accuracy</p>
              <p className="text-lg font-bold text-emerald-400">99.8%</p>
            </div>
          </div>
        </div>

        {/* AI Capabilities Cards */}
        <div className="rounded-xl border border-border bg-card shadow-sm p-4 flex-1">
          <h2 className="text-sm font-semibold text-foreground mb-4">Capabilities</h2>
          <div className="space-y-3">
            {CAPABILITIES.map((cap, idx) => (
              <div key={idx} className="rounded-lg border border-border/50 bg-background p-3 hover:border-primary/30 transition-colors">
                <div className="flex items-center gap-2 mb-1.5">
                  <div className={cn('flex h-6 w-6 items-center justify-center rounded-md', cap.bg)}>
                    <cap.icon className={cn('h-3.5 w-3.5', cap.color)} />
                  </div>
                  <h3 className="text-xs font-semibold text-foreground">{cap.title}</h3>
                </div>
                <p className="text-[11px] text-muted-foreground leading-relaxed">{cap.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </motion.div>

      {/* ── Center Main Area (Chat) ─────────────────────────────────── */}
      <motion.div variants={itemVariants} className="flex-1 flex flex-col rounded-xl border border-border bg-card shadow-sm overflow-hidden h-[600px] md:h-auto">
        
        {/* Header */}
        <div className="flex items-center justify-between border-b border-border p-4 bg-background/50">
          <div>
            <h1 className="text-lg font-bold text-foreground flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-indigo-400" />
              AI Copilot
            </h1>
            <p className="text-xs text-muted-foreground mt-0.5">Ask questions about invoices, fraud investigations and AI-generated reports.</p>
          </div>
          <Button variant="outline" size="sm" onClick={() => setMessages([{ role: 'Assistant', content: "Hello! I am your Sentinel AI Copilot. Ask me any questions about the current analyzed invoice." }])} className="h-8 gap-2 border-border bg-card text-xs hover:bg-accent">
            <RotateCcw className="h-3.5 w-3.5" />
            New Session
          </Button>
        </div>

        {/* Chat Bubbles Area */}
        <div className="flex-1 overflow-y-auto p-6 bg-accent/20">
          {messages.map((msg, idx) => (
            <div key={idx} className={cn("flex gap-4 mb-6", msg.role === 'User' ? "justify-end" : "")}>
              {msg.role === 'Assistant' && (
                <div className="h-8 w-8 rounded-full bg-indigo-500/10 ring-1 ring-indigo-500/30 flex items-center justify-center shrink-0">
                  <Bot className="h-4 w-4 text-indigo-400" />
                </div>
              )}
              <div
                className={cn(
                  "p-5 rounded-2xl shadow-sm text-sm leading-relaxed max-w-[85%]",
                  msg.role === 'User'
                    ? "bg-primary text-primary-foreground rounded-tr-sm"
                    : "bg-card text-foreground border border-border/50 rounded-tl-sm"
                )}
              >
                <p className="whitespace-pre-wrap">{msg.content}</p>
              </div>
              {msg.role === 'User' && (
                <div className="h-8 w-8 rounded-full bg-background border border-border flex items-center justify-center shrink-0">
                  <User className="h-4 w-4 text-foreground" />
                </div>
              )}
            </div>
          ))}

          {/* Typing Indicator */}
          {loading && (
            <div className="flex gap-4">
              <div className="h-8 w-8 rounded-full bg-indigo-500/10 ring-1 ring-indigo-500/30 flex items-center justify-center shrink-0">
                <Bot className="h-4 w-4 text-indigo-400" />
              </div>
              <div className="bg-card p-4 rounded-2xl rounded-tl-sm border border-border/50 shadow-sm flex items-center gap-1.5 h-10">
                <motion.div variants={typingVariants} animate="animate" className="h-1.5 w-1.5 bg-indigo-400/70 rounded-full" />
                <motion.div variants={typingVariants} animate="animate" transition={{ delay: 0.2, duration: 0.6, repeat: Infinity }} className="h-1.5 w-1.5 bg-indigo-400/70 rounded-full" />
                <motion.div variants={typingVariants} animate="animate" transition={{ delay: 0.4, duration: 0.6, repeat: Infinity }} className="h-1.5 w-1.5 bg-indigo-400/70 rounded-full" />
              </div>
            </div>
          )}
        </div>

        {/* Input Area */}
        <div className="border-t border-border p-4 bg-background/50">
          <div className="relative rounded-xl border border-border bg-card shadow-sm focus-within:ring-1 focus-within:ring-primary focus-within:border-primary transition-all p-1">
            <textarea 
              rows={2}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={latestAnalysis ? "Ask Copilot a question about this invoice..." : "Ask Copilot a question (upload an invoice first)..."}
              className="w-full resize-none bg-transparent px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none scrollbar-thin"
            />
            <div className="flex items-center justify-between px-2 pb-1">
              <div className="flex items-center gap-1">
                <button className="p-2 text-muted-foreground hover:text-foreground transition-colors rounded-lg hover:bg-accent">
                  <Paperclip className="h-4 w-4" />
                </button>
                <button className="p-2 text-muted-foreground hover:text-foreground transition-colors rounded-lg hover:bg-accent">
                  <Mic className="h-4 w-4" />
                </button>
              </div>
              <Button
                size="sm"
                onClick={handleSend}
                disabled={loading || !input.trim()}
                className="h-8 gap-2 bg-primary text-primary-foreground hover:bg-primary/90"
              >
                <Send className="h-3.5 w-3.5" />
                Send
              </Button>
            </div>
          </div>
        </div>
      </motion.div>

      {/* ── Right Sidebar (Recommendations & Prompts) ───────────────── */}
      <motion.div variants={itemVariants} className="w-full md:w-64 lg:w-80 flex flex-col gap-6 md:overflow-y-auto scrollbar-thin pl-1">
        
        {/* AI Recommendation Panel */}
        <div className="rounded-xl border border-rose-500/20 bg-rose-500/5 shadow-sm p-5 relative overflow-hidden">
          <div className="absolute top-0 right-0 h-32 w-32 bg-rose-500/10 blur-3xl rounded-full" />
          <h2 className="text-sm font-semibold text-foreground mb-4 flex items-center gap-2">
            <AlertOctagon className="h-4 w-4 text-rose-400" />
            Recommended Action
          </h2>
          <div className="space-y-2 relative z-10">
            <div className="flex items-center justify-between rounded-md bg-rose-500/10 border border-rose-500/20 px-3 py-2">
              <span className="text-sm font-medium text-rose-400">Hold Payment</span>
              <span className="text-xs text-rose-400/70">98% Match</span>
            </div>
            <div className="flex items-center justify-between rounded-md bg-background border border-border/50 px-3 py-2 hover:border-primary/30 transition-colors cursor-pointer">
              <span className="text-sm text-foreground">Contact Vendor</span>
              <span className="text-xs text-muted-foreground">85% Match</span>
            </div>
            <div className="flex items-center justify-between rounded-md bg-background border border-border/50 px-3 py-2 hover:border-primary/30 transition-colors cursor-pointer">
              <span className="text-sm text-foreground">Manual Review</span>
              <span className="text-xs text-muted-foreground">72% Match</span>
            </div>
            <div className="flex items-center justify-between rounded-md bg-background border border-border/50 px-3 py-2 hover:border-primary/30 transition-colors cursor-pointer">
              <span className="text-sm text-foreground">Escalate Investigation</span>
              <span className="text-xs text-muted-foreground">60% Match</span>
            </div>
          </div>
        </div>

        {/* Quick Prompt Cards */}
        <div className="rounded-xl border border-border bg-card shadow-sm p-4">
          <h2 className="text-sm font-semibold text-foreground mb-3 flex items-center gap-2">
            <Lightbulb className="h-4 w-4 text-amber-400" />
            Quick Prompts
          </h2>
          <div className="grid grid-cols-1 gap-2">
            {QUICK_PROMPTS.map((prompt, idx) => (
              <button key={idx} className="flex items-center gap-3 rounded-lg border border-border/50 bg-background p-2.5 text-left hover:border-primary/30 hover:bg-accent transition-colors group">
                <div className="flex h-6 w-6 shrink-0 items-center justify-center rounded-md bg-primary/10 text-primary">
                  <prompt.icon className="h-3.5 w-3.5 group-hover:scale-110 transition-transform" />
                </div>
                <span className="text-xs text-muted-foreground group-hover:text-foreground">{prompt.text}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Suggested Questions Chips */}
        <div className="rounded-xl border border-border bg-card shadow-sm p-4">
          <h2 className="text-sm font-semibold text-foreground mb-3">Suggested Questions</h2>
          <div className="flex flex-wrap gap-2">
            {SUGGESTED_QUESTIONS.map((q, idx) => (
              <span key={idx} className="inline-flex cursor-pointer items-center rounded-full border border-border bg-background px-3 py-1.5 text-[11px] text-muted-foreground hover:border-primary/50 hover:text-foreground transition-colors">
                {q}
              </span>
            ))}
          </div>
        </div>

      </motion.div>
    </motion.div>
  )
}
