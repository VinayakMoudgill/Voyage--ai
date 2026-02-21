import React, { useMemo, useState } from 'react'
import { motion } from 'framer-motion'
import type { CorrelationMatrixResponse } from '../services/api'

const FEATURE_LABELS: Record<string, string> = {
  trip_frequency: 'Trip freq.',
  avg_booking_value: 'Booking value',
  booking_lead_time: 'Lead time',
  destination_diversity: 'Diversity',
  search_count: 'Search',
  seasonal_travel_score: 'Seasonal',
  cancellation_rate: 'Cancel.',
  device_usage_ratio: 'Device',
  avg_session_duration: 'Session',
}

function correlationColor(r: number): string {
  const t = Math.max(-1, Math.min(1, r))
  if (t >= 0) {
    return `rgba(180, 83, 9, ${0.1 + 0.5 * t})`
  }
  return `rgba(30, 64, 175, ${0.1 + 0.5 * -t})`
}

export default function CorrelationHeatmap({ data }: { data: CorrelationMatrixResponse }) {
  const { matrix, columns } = data
  const [tooltip, setTooltip] = useState<{ row: string; col: string; value: number } | null>(null)

  if (!matrix.length || !columns.length) return null

  return (
    <div className="overflow-x-auto">
      <div className="inline-block min-w-full">
        <div
          className="grid gap-px bg-border rounded-xl overflow-hidden shadow-sm"
          style={{ gridTemplateColumns: `100px repeat(${columns.length}, minmax(44px, 1fr))` }}
        >
          <div className="bg-gray-100/80 rounded-tl-xl" />
          {columns.map((col) => (
            <div key={col} className="bg-gray-100/80 px-0.5 py-1.5 text-[10px] font-medium text-gray-600 text-center truncate" title={col}>
              {FEATURE_LABELS[col] || col.slice(0, 8)}
            </div>
          ))}
          {matrix.map((row, i) => (
            <React.Fragment key={row.feature}>
              <div className="bg-gray-50 px-1 py-0.5 text-[10px] font-medium text-primary flex items-center truncate">
                {FEATURE_LABELS[row.feature] || row.feature.slice(0, 10)}
              </div>
              {columns.map((col) => {
                const value = row[col] as number
                const r = typeof value === 'number' ? value : 0
                return (
                  <motion.div
                    key={col}
                    initial={{ opacity: 0.8 }}
                    animate={{ opacity: 1 }}
                    className="h-8 flex items-center justify-center text-[10px] font-mono cursor-default"
                    style={{ backgroundColor: correlationColor(r) }}
                    onMouseEnter={() => setTooltip({ row: row.feature, col, value: r })}
                    onMouseLeave={() => setTooltip(null)}
                  >
                    {r.toFixed(2)}
                  </motion.div>
                )
              })}
            </React.Fragment>
          ))}
        </div>
      </div>
      {tooltip && (
        <p className="mt-2 text-xs text-gray-500">
          {tooltip.row} × {tooltip.col}: <span className="font-mono">{tooltip.value.toFixed(3)}</span>
        </p>
      )}
    </div>
  )
}
