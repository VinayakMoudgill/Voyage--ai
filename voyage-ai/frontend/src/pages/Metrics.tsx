import { motion } from 'framer-motion'
import useVoyageData from '../hooks/useVoyageData'

export default function Metrics() {
  const { metrics, loading, error } = useVoyageData()

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-primary">Metrics</h1>
        <p className="text-sm text-gray-600 mt-1">Cluster evaluation metrics for the active model.</p>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {loading && <p className="text-sm text-gray-500">Loading…</p>}

      {!loading && metrics && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            className="bg-card border border-border rounded-lg p-4 shadow-sm"
          >
            <p className="text-xs font-medium text-gray-500">Silhouette score</p>
            <p className="mt-1 text-xl font-semibold text-primary">
              {metrics.silhouette_score != null ? metrics.silhouette_score.toFixed(4) : '—'}
            </p>
          </motion.div>
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.05 }}
            className="bg-card border border-border rounded-lg p-4 shadow-sm"
          >
            <p className="text-xs font-medium text-gray-500">Davies–Bouldin</p>
            <p className="mt-1 text-xl font-semibold text-primary">
              {metrics.davies_bouldin_score != null ? metrics.davies_bouldin_score.toFixed(4) : '—'}
            </p>
          </motion.div>
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="bg-card border border-border rounded-lg p-4 shadow-sm"
          >
            <p className="text-xs font-medium text-gray-500">Calinski–Harabasz</p>
            <p className="mt-1 text-xl font-semibold text-primary">
              {metrics.calinski_harabasz_score != null ? metrics.calinski_harabasz_score.toFixed(2) : '—'}
            </p>
          </motion.div>
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.15 }}
            className="bg-card border border-border rounded-lg p-4 shadow-sm"
          >
            <p className="text-xs font-medium text-gray-500">Clusters</p>
            <p className="mt-1 text-xl font-semibold text-primary">{metrics.n_clusters}</p>
          </motion.div>
        </div>
      )}

      {!loading && metrics?.elbow_scores?.silhouette && metrics.elbow_scores.silhouette.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-card border border-border rounded-lg p-6 shadow-sm"
        >
          <h2 className="text-lg font-medium text-primary mb-4">Silhouette by k</h2>
          <div className="flex gap-1 items-end h-24">
            {metrics.elbow_scores.silhouette.map((v, i) => (
              <div
                key={i}
                className="flex-1 min-w-[12px] rounded-t bg-secondary/70 hover:bg-secondary"
                style={{ height: `${Math.max(8, (v ?? 0) * 100)}%` }}
                title={`k=${i + 2}: ${(v ?? 0).toFixed(3)}`}
              />
            ))}
          </div>
          <div className="flex gap-1 mt-2 text-xs text-gray-500">
            {metrics.elbow_scores.silhouette.map((_, i) => (
              <span key={i} className="flex-1 text-center">
                k={i + 2}
              </span>
            ))}
          </div>
        </motion.div>
      )}
    </div>
  )
}
