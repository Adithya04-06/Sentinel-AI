import React, { createContext, useContext, useState } from 'react'

interface AnalysisStore {
  latestAnalysis: any | null
  setLatestAnalysis: (data: any) => void
}

const AnalysisContext = createContext<AnalysisStore | undefined>(undefined)

export function AnalysisProvider({ children }: { children: React.ReactNode }) {
  const [latestAnalysis, setLatestAnalysis] = useState<any | null>(null)

  return (
    <AnalysisContext.Provider value={{ latestAnalysis, setLatestAnalysis }}>
      {children}
    </AnalysisContext.Provider>
  )
}

export function useAnalysisStore() {
  const context = useContext(AnalysisContext)
  if (!context) {
    throw new Error('useAnalysisStore must be used within an AnalysisProvider')
  }
  return context
}
