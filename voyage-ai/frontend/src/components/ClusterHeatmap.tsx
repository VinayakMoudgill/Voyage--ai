import React, { useMemo, useState } from 'react'
import { motion } from 'framer-motion'
import type { ClusterHeatmapResponse } from '../services/api'

const FEATURE_LABELS: Record<string, string> = {
  trip_frequency: 'Trip frequency',
  avg_booking_value: 'Avg. booking value',
  booking_lead_time: 'Booking lead time',
  destination_diversity: 'Destination diversity',
  search_count: 'Search count',
  seasonal_travel_score: 'Seasonal travel',
  cancellation_rate: 'Cancellation rate',
  device_usage_ratio: 'Device usage',
  avg_session_duration: 'Session duration',
}

function getDivergingColor(z: number): string {
  const t = Math.max(-2, Math.min(2, z)) / 2
  if (t <= 0) {
    const a = 1 + t
    return `rgba(30, 64, 175, ${0.15 + 0.5 * a})`
  }
  return `rgba(180, 83, 9, ${0.15 + 0.5 * t})`
}

export default function ClusterHeatmap({ data }: { data: ClusterHeatmapResponse }) {
  const { rows, columns } = data
  const [tooltip, setTooltip] = useState<{ row: string; col: string; value: number } | null>(null)

  const scale = useMemo(() => {
    let minZ = 0
    let maxZ = 0
    rows.forEach((row) => {
      columns.forEach((col) => {
        const v = row[col] as number
        if (typeof v === 'number') {
          minZ = Math.min(minZ, v)
          maxZ = Math.max(maxZ, v)
        }
      })
    })
    const range = Math.max(maxZ - minZ, 0.01)
    return (z: number) => Math.max(-1, Math.min(1, (z - minZ) / range * 2 - 1))
  }, [rows, columns])

  if (!rows.length || !columns.length) return null

  return (
    <div className="overflow-x-auto">
      <div className="inline-block min-w-full">
        <div className="grid gap-px bg-border rounded-xl overflow-hidden shadow-sm" style={{ gridTemplateColumns: `120px repeat(${columns.length}, minmax(72px, 1fr))` }}>
          {/* Header row */}
          <div className="bg-gray-100/80 px-2 py-2 text-xs font-medium text-gray-600 rounded-tl-xl" />
          {columns.map((col) => (
            <div key={col} className="bg-gray-100/80 px-1 py-2 text-xs font-medium text-gray-600 text-center truncate" title={FEATURE_LABELS[col] || col}>
              {FEATURE_LABELS[col] || col.replace(/_/g, ' ')}
            </div>
          ))}
          {rows.map((row) => (
            <React.Fragment key={row.cluster_id}>
              <div className="bg-gray-50 px-2 py-1.5 text-sm font-medium text-primary flex items-center">
                {row.cluster_label}
              </div>
              {columns.map((col) => {
                const value = row[col] as number
                const z = typeof value === 'number' ? value : 0
                const normalized = scale(z)
                const bg = getDivergingColor(normalized)
                return (
                  <motion.div
                    key={`${row.cluster_id}-${col}`}
                    initial={{ opacity: 0.7 }}
                    animate={{ opacity: 1 }}
                    className="h-10 flex items-center justify-center text-xs text-primary/90 cursor-default relative"
                    style={{ backgroundColor: bg }}
                    onMouseEnter={() => setTooltip({ row: row.cluster_label, col: FEATURE_LABELS[col] || col, value: z })}
                    onMouseLeave={() => setTooltip(null)}
                  >
                    <span className="font-mono">{z.toFixed(2)}</span>
                  </motion.div>
                )
              })}
            </React.Fragment>
          ))}
        </div>
      </div>
      {/* Legend */}
      <div className="flex items-center gap-4 mt-3 text-xs text-gray-500">
        <span>Low (z)</span>
        <div className="flex gap-0.5 h-3 w-48 rounded overflow-hidden">
          {[-1, -0.5, 0, 0.5, 1].map((z) => (
            <div key={z} className="flex-1" style={{ backgroundColor: getDivergingColor(z) }} />
          ))}
        </div>
        <span>High (z)</span>
      </div>
      {tooltip && (
        <p className="mt-2 text-xs text-gray-500">
          {tooltip.row} · {tooltip.col}: <span className="font-mono">{tooltip.value.toFixed(3)}</span>
        </p>
      )}
    </div>
  )
}
