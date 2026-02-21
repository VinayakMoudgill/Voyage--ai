import { motion } from 'framer-motion'
import useVoyageData from '../hooks/useVoyageData'

export default function Insights() {
  const { insights, loading, error } = useVoyageData()

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-primary">Insights</h1>
        <p className="text-sm text-gray-600 mt-1">Generated business insights and recommendations.</p>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {loading && <p className="text-sm text-gray-500">Loading…</p>}

      {!loading && insights && (
        <div className="space-y-4">
          {insights.global_insights.map((line, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className="bg-card border border-border rounded-lg p-5 shadow-sm"
            >
              <h3 className="text-base font-semibold text-primary">Summary insight</h3>
              <p className="mt-2 text-sm text-gray-600">{line}</p>
            </motion.div>
          ))}
          {insights.segments.map((seg, i) => (
            <motion.div
              key={seg.segment_id}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: (insights.global_insights.length + i) * 0.05 }}
              className="bg-card border border-border rounded-lg p-5 shadow-sm"
            >
              <h3 className="text-base font-semibold text-primary">{seg.name}</h3>
              <p className="mt-1 text-sm text-gray-500">
                {seg.size} travellers
                {seg.percentage != null && ` · ${seg.percentage}%`}
              </p>
              {seg.marketing_suggestions && seg.marketing_suggestions.length > 0 && (
                <div className="mt-3">
                  <p className="text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Business recommendation
                  </p>
                  <ul className="mt-1 space-y-1 text-sm text-gray-600">
                    {seg.marketing_suggestions.map((s, j) => (
                      <li key={j}>• {s}</li>
                    ))}
                  </ul>
                </div>
              )}
            </motion.div>
          ))}
        </div>
      )}
    </div>
  )
}
