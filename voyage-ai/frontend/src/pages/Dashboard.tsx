import { useEffect } from 'react'
import { useOutletContext } from 'react-router-dom'
import { motion } from 'framer-motion'
import useVoyageData from '../hooks/useVoyageData'
import KPICard from '../components/KPICard'
import ClusterScatter from '../components/ClusterScatter'
import SegmentDonut from '../components/SegmentDonut'
import { cn } from '../utils/cn'

type OutletContext = { setModelVersion: (v: string | null) => void }

export default function Dashboard() {
  const { segments, metrics, loading, error, refetch } = useVoyageData()
  const { setModelVersion } = useOutletContext<OutletContext>()

  useEffect(() => {
    if (segments?.model_version) setModelVersion(segments.model_version)
  }, [segments?.model_version, setModelVersion])

  const totalTravellers = segments?.segments.reduce((s, seg) => s + seg.size, 0) ?? 0
  const activeSegments = segments?.segments.length ?? 0
  const bestAlgorithm = metrics?.algorithm ?? '—'
  const silhouetteScore =
    metrics?.silhouette_score != null ? metrics.silhouette_score.toFixed(3) : '—'

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-primary dark:text-gray-100">Dashboard</h1>
        <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">Overview of segmentation and model performance.</p>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}. Upload data and train a model to see the dashboard.
        </div>
      )}

      {loading && (
        <div className="text-sm text-gray-500 dark:text-gray-400">Loading…</div>
      )}

      {!loading && segments && (
        <>
          <section>
            <h2 className="text-lg font-medium text-primary dark:text-gray-100 mb-4">Key metrics</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <KPICard label="Total Travellers" value={totalTravellers} delay={0} />
              <KPICard label="Active Segments" value={activeSegments} delay={0.05} />
              <KPICard label="Best Performing Algorithm" value={bestAlgorithm} delay={0.1} />
              <KPICard label="Silhouette Score" value={silhouetteScore} delay={0.15} />
            </div>
          </section>

          <section>
            <h2 className="text-lg font-medium text-primary dark:text-gray-100 mb-4">Cluster visualization</h2>
            <div className="grid grid-cols-1 lg:grid-cols-10 gap-6">
              <div className={cn('bg-card dark:bg-card-dark border border-border dark:border-border-dark rounded-lg p-4 shadow-sm', 'lg:col-span-7')}>
                <p className="text-xs font-medium text-gray-500 dark:text-gray-300 mb-2">UMAP scatter</p>
                {segments.embedding_2d && segments.labels ? (
                  <ClusterScatter
                    embedding={segments.embedding_2d}
                    labels={segments.labels}
                    segments={segments.segments}
                  />
                ) : (
                  <div className="h-[360px] flex items-center justify-center text-sm text-gray-500">
                    No 2D embedding available.
                  </div>
                )}
              </div>
              <div className={cn('bg-card dark:bg-card-dark border border-border dark:border-border-dark rounded-lg p-4 shadow-sm', 'lg:col-span-3')}>
                <p className="text-xs font-medium text-gray-500 dark:text-gray-300 mb-2">Segment distribution</p>
                <SegmentDonut segments={segments.segments} />
              </div>
            </div>
          </section>

          {metrics && (
            <section>
              <h2 className="text-lg font-medium text-primary dark:text-gray-100 mb-4">Algorithm comparison</h2>
              <div className="bg-card dark:bg-card-dark border border-border dark:border-border-dark rounded-lg shadow-sm overflow-hidden">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-border dark:border-border-dark bg-gray-50 dark:bg-gray-800">
                      <th className="text-left py-3 px-4 font-medium text-gray-700 dark:text-gray-300">Algorithm</th>
                      <th className="text-left py-3 px-4 font-medium text-gray-700 dark:text-gray-300">Silhouette</th>
                      <th className="text-left py-3 px-4 font-medium text-gray-700 dark:text-gray-300">DB Score</th>
                      <th className="text-left py-3 px-4 font-medium text-gray-700 dark:text-gray-300">CH Index</th>
                      <th className="text-left py-3 px-4 font-medium text-gray-700 dark:text-gray-300">Selected</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr className="border-b border-border dark:border-border-dark hover:bg-gray-50/50 dark:hover:bg-gray-800/50">
                      <td className="py-3 px-4 text-gray-700 dark:text-gray-200">{metrics.algorithm}</td>
                      <td className="py-3 px-4 text-gray-600 dark:text-gray-400">
                        {metrics.silhouette_score != null ? metrics.silhouette_score.toFixed(4) : '—'}
                      </td>
                      <td className="py-3 px-4 text-gray-600 dark:text-gray-400">
                        {metrics.davies_bouldin_score != null ? metrics.davies_bouldin_score.toFixed(4) : '—'}
                      </td>
                      <td className="py-3 px-4 text-gray-600 dark:text-gray-400">
                        {metrics.calinski_harabasz_score != null ? metrics.calinski_harabasz_score.toFixed(4) : '—'}
                      </td>
                      <td className="py-3 px-4">
                        <span className="inline-flex items-center rounded-full bg-secondary/10 px-2 py-0.5 text-xs font-medium text-secondary">
                          Current
                        </span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </section>
          )}
        </>
      )}
    </div>
  )
}
