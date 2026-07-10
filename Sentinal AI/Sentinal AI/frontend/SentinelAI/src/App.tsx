import { RouterProvider } from 'react-router-dom'
import { router } from '@/router'
import { AnalysisProvider } from '@/hooks/useAnalysisStore'

/**
 * App
 *
 * Application root. Mounts the router and provides it to the tree.
 * All layout, theming, and global context providers should be added here
 * as the application grows.
 */
export default function App() {
  return (
    <AnalysisProvider>
      <RouterProvider router={router} />
    </AnalysisProvider>
  )
}
