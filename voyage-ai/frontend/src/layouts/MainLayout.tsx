import { useState, useCallback, useEffect } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import TopNav from './TopNav'
import Sidebar from './Sidebar'

const DARK_STORAGE_KEY = 'voyage-ai-dark'

export default function MainLayout() {
  const location = useLocation()
  const [darkMode, setDarkMode] = useState(() => {
    if (typeof window === 'undefined') return false
    return window.localStorage.getItem(DARK_STORAGE_KEY) === 'true'
  })
  const [modelVersion, setModelVersion] = useState<string | null>(null)

  useEffect(() => {
    const root = document.documentElement
    if (darkMode) root.classList.add('dark')
    else root.classList.remove('dark')
    try {
      window.localStorage.setItem(DARK_STORAGE_KEY, darkMode ? 'true' : 'false')
    } catch {
      // ignore
    }
  }, [darkMode])

  const handleVersionChange = useCallback((version: string) => {
    setModelVersion(version)
  }, [])

  return (
    <div className="min-h-screen bg-surface dark:bg-surface-dark">
      <TopNav
        modelVersion={modelVersion}
        onVersionChange={handleVersionChange}
        darkMode={darkMode}
        onDarkModeToggle={() => setDarkMode((d) => !d)}
      />
      <Sidebar />
      <main className="pl-16 md:pl-60 pt-16 min-h-screen bg-surface dark:bg-surface-dark">
        <div className="p-8 max-w-[1600px] mx-auto bg-surface dark:bg-surface-dark">
          <AnimatePresence mode="wait">
            <motion.div
              key={location.pathname || 'root'}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.2 }}
            >
              <Outlet context={{ modelVersion, setModelVersion }} />
            </motion.div>
          </AnimatePresence>
        </div>
      </main>
    </div>
  )
}
