import { useState, useCallback, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Cell,
  ScatterChart,
  Scatter,
  ReferenceLine,
  Legend,
} from 'recharts'
import ClusterHeatmap from '../components/ClusterHeatmap'
import CorrelationHeatmap from '../components/CorrelationHeatmap'
import {
  getClusterHeatmap,
  getCorrelation,
  getFeatureDistribution,
  getClusterSizes,
  getUmapScatter,
  getShap,
  type ClusterHeatmapResponse,
  type CorrelationMatrixResponse,
  type FeatureDistributionResponse,
  type ClusterSizesResponse,
  type UmapScatterResponse,
  type ShapResponse,
  type UmapPoint,
} from '../services/api'

const FEATURE_OPTIONS = [
  'trip_frequency',
  'avg_booking_value',
  'destination_diversity',
  'avg_session_duration',
  'search_count',
  'booking_lead_time',
  'cancellation_rate',
  'device_usage_ratio',
  'seasonal_travel_score',
]

const SCATTER_COLORS = ['#14532D', '#C2410C', '#1E293B', '#4B5563', '#6B7280', '#9CA3AF', '#B45309', '#0F766E']

export default function Analytics() {
  const [heatmap, setHeatmap] = useState<ClusterHeatmapResponse | null>(null)
  const [correlation, setCorrelation] = useState<CorrelationMatrixResponse | null>(null)
  const [featureDist, setFeatureDist] = useState<FeatureDistributionResponse | null>(null)
  const [clusterSizes, setClusterSizes] = useState<ClusterSizesResponse | null>(null)
  const [umapData, setUmapData] = useState<UmapScatterResponse | null>(null)
  const [shapData, setShapData] = useState<ShapResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [selectedFeature, setSelectedFeature] = useState(FEATURE_OPTIONS[0])
  const [clusterFilter, setClusterFilter] = useState<number | 'all'>('all')

  const fetchAll = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [h, c, f, s, u, sh] = await Promise.all([
        getClusterHeatmap().then((r) => r.data).catch(() => null),
        getCorrelation().then((r) => r.data).catch(() => null),
        getFeatureDistribution(selectedFeature).then((r) => r.data).catch(() => null),
        getClusterSizes().then((r) => r.data).catch(() => null),
        getUmapScatter().then((r) => r.data).catch(() => null),
        getShap().then((r) => r.data).catch(() => null),
      ])
      setHeatmap(h)
      setCorrelation(c)
      setFeatureDist(f)
      setClusterSizes(s)
      setUmapData(u)
      setShapData(sh)
    } catch (e: unknown) {
      setError(e && typeof e === 'object' && 'message' in e ? String((e as Error).message) : 'Failed to load analytics')
    } finally {
      setLoading(false)
    }
  }, [selectedFeature])

  useEffect(() => {
    fetchAll()
  }, [fetchAll])

  useEffect(() => {
    if (selectedFeature && !loading) {
      getFeatureDistribution(selectedFeature)
        .then((r) => setFeatureDist(r.data))
        .catch(() => setFeatureDist(null))
    }
  }, [selectedFeature])

  const umapPointsFiltered =
    umapData?.points && clusterFilter !== 'all'
      ? umapData.points.filter((p) => p.cluster_id === clusterFilter)
      : umapData?.points ?? []

  const scatterByCluster = umapData?.points.reduce((acc, p) => {
    const id = p.cluster_id
    if (!acc[id]) acc[id] = []
    acc[id].push(p)
    return acc
  }, {} as Record<number, UmapPoint[]>) ?? {}

  const clusterIds = Object.keys(scatterByCluster).map(Number).sort((a, b) => a - b)

  const Card = ({ children, title, className = '' }: { children: React.ReactNode; title?: string; className?: string }) => (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className={`bg-card border border-border rounded-xl p-6 shadow-sm ${className}`}
    >
      {title && <h2 className="text-lg font-medium text-primary mb-4">{title}</h2>}
      {children}
    </motion.div>
  )

  if (loading && !heatmap) {
    return (
      <div className="space-y-8 p-8">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-primary">Model Analytics</h1>
          <p className="text-sm text-gray-600 mt-1">Deep insights into traveler segmentation behavior.</p>
        </div>
        <div className="flex items-center justify-center py-16 text-gray-500">Loading analytics…</div>
      </div>
    )
  }

  return (
    <div className="space-y-8 p-8">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-primary">Model Analytics</h1>
          <p className="text-sm text-gray-600 mt-1">Deep insights into traveler segmentation behavior.</p>
        </div>
        <button
          type="button"
          onClick={() => { setLoading(true); fetchAll(); }}
          disabled={loading}
          className="px-3 py-1.5 rounded-lg border border-border bg-white text-sm font-medium text-primary hover:bg-gray-50 disabled:opacity-50"
        >
          {loading ? 'Loading…' : 'Refresh'}
        </button>
      </div>

      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {/* Row 1: Cluster heatmap */}
      <Card title="Cluster heatmap (z-score by feature)">
        {heatmap ? <ClusterHeatmap data={heatmap} /> : <p className="text-sm text-gray-500">No model or data. Train first.</p>}
      </Card>

      {/* Row 2: Correlation + Cluster sizes */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <Card title="Feature correlation (Pearson)">
          {correlation ? <CorrelationHeatmap data={correlation} /> : <p className="text-sm text-gray-500">Unavailable.</p>}
        </Card>
        <Card title="Cluster size distribution">
          {clusterSizes && clusterSizes.sizes.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={clusterSizes.cluster_ids.map((id, i) => ({ name: clusterSizes.cluster_labels[i] || `Cluster ${id}`, size: clusterSizes.sizes[i], cluster_id: id }))} margin={{ top: 8, right: 8, bottom: 24, left: 8 }}>
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="size" fill="#14532D" radius={[4, 4, 0, 0]}>
                    {clusterSizes.cluster_ids.map((_, i) => (
                      <Cell key={i} fill={SCATTER_COLORS[i % SCATTER_COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="text-sm text-gray-500">No cluster data.</p>
          )}
        </Card>
      </div>

      {/* Row 3: Feature distribution */}
      <Card title="Feature distribution by cluster">
        <div className="mb-4 flex items-center gap-2">
          <label className="text-sm font-medium text-gray-700">Feature</label>
          <select
            value={selectedFeature}
            onChange={(e) => setSelectedFeature(e.target.value)}
            className="rounded-lg border border-border bg-white px-3 py-1.5 text-sm text-primary"
          >
            {FEATURE_OPTIONS.map((f) => (
              <option key={f} value={f}>
                {f.replace(/_/g, ' ')}
              </option>
            ))}
          </select>
        </div>
        {featureDist && featureDist.by_cluster.length > 0 ? (
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={featureDist.by_cluster.map((c) => ({ name: c.cluster_label, mean: c.mean, min: c.min, max: c.max, q25: c.q25, q75: c.q75 }))}
                margin={{ top: 8, right: 8, bottom: 24, left: 8 }}
              >
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip formatter={(value: number) => value.toFixed(3)} />
                <ReferenceLine y={0} stroke="#E5E7EB" />
                <Bar dataKey="mean" fill="#14532D" radius={[4, 4, 0, 0]} name="Mean" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="text-sm text-gray-500">Select a feature or train a model.</p>
        )}
      </Card>

      {/* Row 4: UMAP scatter */}
      <Card title="UMAP 2D embedding">
        <div className="mb-4 flex items-center gap-2">
          <label className="text-sm font-medium text-gray-700">Cluster filter</label>
          <select
            value={clusterFilter === 'all' ? 'all' : clusterFilter}
            onChange={(e) => setClusterFilter(e.target.value === 'all' ? 'all' : Number(e.target.value))}
            className="rounded-lg border border-border bg-white px-3 py-1.5 text-sm text-primary"
          >
            <option value="all">All clusters</option>
            {clusterIds.map((id) => (
              <option key={id} value={id}>
                Cluster {id}
              </option>
            ))}
          </select>
        </div>
        {umapPointsFiltered.length > 0 ? (
          <div className="h-[400px]">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 16, right: 16, bottom: 24, left: 24 }}>
                <XAxis type="number" dataKey="x" name="UMAP 1" tick={{ fontSize: 11 }} />
                <YAxis type="number" dataKey="y" name="UMAP 2" tick={{ fontSize: 11 }} />
                <Tooltip
                  cursor={{ strokeDasharray: '3 3' }}
                  content={({ active, payload }) => {
                    if (!active || !payload?.length) return null
                    const p = payload[0].payload as UmapPoint
                    return (
                      <div className="bg-white border border-border rounded-lg shadow-lg px-3 py-2 text-xs">
                        <p className="font-medium">Cluster {p.cluster_id}</p>
                        {p.trip_frequency != null && <p>Trip frequency: {p.trip_frequency.toFixed(3)}</p>}
                        {p.avg_booking_value != null && <p>Avg. booking value: {p.avg_booking_value.toFixed(3)}</p>}
                      </div>
                    )
                  }}
                />
                <Legend />
                {clusterFilter === 'all'
                  ? clusterIds.map((id, i) => (
                      <Scatter
                        key={id}
                        name={`Cluster ${id}`}
                        data={scatterByCluster[id] ?? []}
                        fill={SCATTER_COLORS[i % SCATTER_COLORS.length]}
                        fillOpacity={0.7}
                      />
                    ))
                  : [
                      <Scatter
                        key="single"
                        name={`Cluster ${clusterFilter}`}
                        data={umapPointsFiltered}
                        fill={SCATTER_COLORS[clusterFilter % SCATTER_COLORS.length]}
                        fillOpacity={0.7}
                      />,
                    ]}
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="text-sm text-gray-500">No 2D embedding. Retrain with UMAP enabled.</p>
        )}
      </Card>

      {/* Row 5: SHAP / feature importance */}
      <Card title="Feature importance by cluster (top 5)">
        {shapData && shapData.by_cluster.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {shapData.by_cluster.map((c) => (
              <div key={c.cluster_id} className="border border-border rounded-lg p-4 bg-gray-50/50">
                <h3 className="text-sm font-medium text-primary mb-3">Cluster {c.cluster_id}</h3>
                <div className="h-32">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      layout="vertical"
                      data={c.top_features}
                      margin={{ top: 0, right: 8, bottom: 0, left: 80 }}
                    >
                      <XAxis type="number" tick={{ fontSize: 10 }} />
                      <YAxis type="category" dataKey="feature" width={76} tick={{ fontSize: 10 }} />
                      <Tooltip formatter={(v: number) => v.toFixed(3)} />
                      <Bar dataKey="importance" fill="#14532D" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-sm text-gray-500">Feature importance not available.</p>
        )}
      </Card>
    </div>
  )
}
