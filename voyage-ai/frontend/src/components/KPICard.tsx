import { motion } from 'framer-motion'

interface KPICardProps {
  label: string
  value: string | number
  delay?: number
}

export default function KPICard({ label, value, delay = 0 }: KPICardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay }}
      whileHover={{ scale: 1.01 }}
      className="bg-card dark:bg-card-dark border border-border dark:border-border-dark rounded-lg p-4 shadow-sm"
    >
      <p className="text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">{label}</p>
      <p className="mt-1 text-2xl font-semibold tracking-tight text-primary dark:text-gray-100">{value}</p>
    </motion.div>
  )
}
