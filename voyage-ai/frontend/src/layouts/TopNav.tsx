import { useState } from 'react'
import { motion } from 'framer-motion'
import { cn } from '../utils/cn'
import { IconMoon, IconSun } from '../components/icons'

interface TopNavProps {
  modelVersion: string | null
  onVersionChange?: (version: string) => void
  darkMode: boolean
  onDarkModeToggle: () => void
}

export default function TopNav({ modelVersion, onVersionChange, darkMode, onDarkModeToggle }: TopNavProps) {
  const [dropdownOpen, setDropdownOpen] = useState(false)

  return (
    <header className="fixed top-0 left-0 right-0 z-40 h-16 bg-card dark:bg-card-dark border-b border-border dark:border-border-dark shadow-sm">
      <div className="h-full px-6 flex items-center justify-between max-w-[1920px] mx-auto">
        <div className="flex items-baseline gap-2">
          <span className="text-xl font-semibold tracking-tight text-primary">Voyage AI</span>
          <span className="text-xs text-gray-500 dark:text-gray-400 hidden sm:inline">Enterprise Analytics</span>
        </div>

        <div className="flex items-center gap-4">
          {modelVersion && (
            <div className="relative">
              <button
                type="button"
                onClick={() => setDropdownOpen((o) => !o)}
                className="flex items-center gap-2 px-3 py-2 rounded-lg border border-border dark:border-border-dark bg-surface dark:bg-surface-dark text-sm text-gray-600 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-800"
              >
                <span>Model: {modelVersion}</span>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </button>
              {dropdownOpen && (
                <>
                  <div className="fixed inset-0 z-10" onClick={() => setDropdownOpen(false)} />
                  <motion.div
                    initial={{ opacity: 0, y: -4 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="absolute right-0 mt-1 py-1 w-48 bg-card dark:bg-card-dark border border-border dark:border-border-dark rounded-lg shadow-sm z-20"
                  >
                    <button
                      type="button"
                      onClick={() => {
                        onVersionChange?.(modelVersion)
                        setDropdownOpen(false)
                      }}
                      className="w-full text-left px-3 py-2 text-sm text-gray-700 dark:text-gray-200 hover:bg-gray-50 dark:hover:bg-gray-800"
                    >
                      {modelVersion} (current)
                    </button>
                  </motion.div>
                </>
              )}
            </div>
          )}
          <button
            type="button"
            onClick={onDarkModeToggle}
            className="p-2 rounded-lg text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 hover:text-primary"
            aria-label="Toggle dark mode"
          >
            {darkMode ? <IconSun /> : <IconMoon />}
          </button>
          <div className="w-9 h-9 rounded-full bg-secondary flex items-center justify-center text-white text-sm font-medium">
            U
          </div>
        </div>
      </div>
    </header>
  )
}
