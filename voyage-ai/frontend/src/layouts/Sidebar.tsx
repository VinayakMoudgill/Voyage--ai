import { useRef, useState, useEffect } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import { motion } from 'framer-motion'
import { cn } from '../utils/cn'
import {
  IconChart,
  IconUpload,
  IconSettings,
  IconLayers,
  IconLightbulb,
  IconBarChart,
  IconActivity,
  IconHeatmap,
} from '../components/icons'

const navItems = [
  { to: '/', label: 'Dashboard', icon: IconChart },
  { to: '/upload', label: 'Data Upload', icon: IconUpload },
  { to: '/training', label: 'Model Training', icon: IconSettings },
  { to: '/segments', label: 'Segments', icon: IconLayers },
  { to: '/analytics', label: 'Analytics', icon: IconHeatmap },
  { to: '/insights', label: 'Insights', icon: IconLightbulb },
  { to: '/metrics', label: 'Metrics', icon: IconBarChart },
  { to: '/predictions', label: 'Predictions', icon: IconActivity },
]

const INDICATOR_HEIGHT = 24

function SidebarNavDesktop() {
  const location = useLocation()
  const navRef = useRef<HTMLElement>(null)
  const linkRefs = useRef<(HTMLAnchorElement | null)[]>([])
  const [indicatorTop, setIndicatorTop] = useState(0)
  const [indicatorVisible, setIndicatorVisible] = useState(false)

  const activeIndex = navItems.findIndex(({ to }) =>
    to === '/' ? location.pathname === '/' : location.pathname.startsWith(to)
  )

  useEffect(() => {
    if (activeIndex < 0 || !navRef.current) return
    const el = linkRefs.current[activeIndex]
    if (!el) return
    const nav = navRef.current.getBoundingClientRect()
    const link = el.getBoundingClientRect()
    const top = link.top - nav.top + (link.height / 2) - (INDICATOR_HEIGHT / 2)
    setIndicatorTop(top)
    setIndicatorVisible(true)
  }, [activeIndex, location.pathname])

  return (
    <aside className="fixed left-0 top-16 z-30 w-60 h-[calc(100vh-4rem)] bg-card dark:bg-card-dark border-r border-border dark:border-border-dark hidden md:block">
      <nav ref={navRef} className="relative py-4 px-3 space-y-0.5">
        {indicatorVisible && (
          <motion.span
            className="absolute left-0 w-1 bg-secondary rounded-r pointer-events-none"
            style={{ height: INDICATOR_HEIGHT }}
            initial={false}
            animate={{ top: indicatorTop }}
            transition={{ type: 'spring', stiffness: 400, damping: 35 }}
            aria-hidden
          />
        )}
        {navItems.map(({ to, label, icon: Icon }, i) => (
          <NavLink
            key={to}
            ref={(el) => { linkRefs.current[i] = el }}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              cn(
                'relative flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800 hover:text-primary',
                isActive && 'text-secondary font-medium bg-secondary/5 dark:bg-secondary/10'
              )
            }
          >
            <Icon />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>
    </aside>
  )
}

function SidebarNavMobile() {
  const location = useLocation()
  const navRef = useRef<HTMLElement>(null)
  const linkRefs = useRef<(HTMLAnchorElement | null)[]>([])
  const [indicatorTop, setIndicatorTop] = useState(0)
  const [indicatorVisible, setIndicatorVisible] = useState(false)

  const activeIndex = navItems.findIndex(({ to }) =>
    to === '/' ? location.pathname === '/' : location.pathname.startsWith(to)
  )

  useEffect(() => {
    if (activeIndex < 0 || !navRef.current) return
    const el = linkRefs.current[activeIndex]
    if (!el) return
    const nav = navRef.current.getBoundingClientRect()
    const link = el.getBoundingClientRect()
    const top = link.top - nav.top + (link.height / 2) - (INDICATOR_HEIGHT / 2)
    setIndicatorTop(top)
    setIndicatorVisible(true)
  }, [activeIndex, location.pathname])

  return (
    <aside className="fixed left-0 top-16 z-30 w-16 h-[calc(100vh-4rem)] bg-card dark:bg-card-dark border-r border-border dark:border-border-dark flex flex-col py-4 md:hidden">
      <nav ref={navRef} className="relative flex flex-col items-center space-y-1">
        {indicatorVisible && (
          <motion.span
            className="absolute left-0 w-1 bg-secondary rounded-r pointer-events-none"
            style={{ height: INDICATOR_HEIGHT }}
            initial={false}
            animate={{ top: indicatorTop }}
            transition={{ type: 'spring', stiffness: 400, damping: 35 }}
            aria-hidden
          />
        )}
        {navItems.map(({ to, label, icon: Icon }, i) => (
          <NavLink
            key={to}
            ref={(el) => { linkRefs.current[i] = el }}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              cn(
                'relative flex items-center justify-center w-12 h-12 rounded-lg text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800 hover:text-primary',
                isActive && 'text-secondary font-medium bg-secondary/5 dark:bg-secondary/10'
              )
            }
            title={label}
          >
            <Icon />
          </NavLink>
        ))}
      </nav>
    </aside>
  )
}

export default function Sidebar() {
  return (
    <>
      <SidebarNavMobile />
      <SidebarNavDesktop />
    </>
  )
}
