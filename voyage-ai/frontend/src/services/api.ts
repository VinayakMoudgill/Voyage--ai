/**
 * API client and types for Voyage AI backend.
 */
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || '/api/v1'

export const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
})

export interface TrainRequest {
  dataset_path?: string
  algorithm?: string
  n_clusters?: number
  scaler?: string
  use_umap?: boolean
  run_name?: string
}

export interface TrainResponse {
  status: string
  message: string
  run_id?: string
  model_version?: string
  n_clusters?: number
  algorithm?: string
}

export interface SegmentInfo {
  segment_id: number
  name: string
  size: number
  percentage: number
  profile: Record<string, unknown>
  marketing_suggestions: string[]
}

export interface SegmentsResponse {
  segments: SegmentInfo[]
  algorithm: string
  model_version?: string
  embedding_2d?: number[][]
  labels?: number[]
}

export interface MetricsResponse {
  silhouette_score?: number
  davies_bouldin_score?: number
  calinski_harabasz_score?: number
  bic?: number
  aic?: number
  n_clusters: number
  algorithm: string
  model_version?: string
  elbow_scores?: { inertia?: number[]; silhouette?: number[] }
}

export interface InsightsResponse {
  segments: Array<{
    segment_id: number
    name: string
    size: number
    percentage?: number
    profile?: Record<string, unknown>
    marketing_suggestions?: string[]
  }>
  global_insights: string[]
  model_version?: string
}

export interface PredictRequest {
  trip_frequency: number
  avg_booking_value: number
  destination_diversity: number
  avg_session_duration: number
  search_count: number
  booking_lead_time: number
  cancellation_rate: number
  device_usage_ratio: number
  seasonal_travel_score: number
}

export interface PredictResponse {
  segment_id: number
  segment_name: string
  confidence?: number
  shap_values?: Record<string, number>
}

export const uploadCsv = (file: File) => {
  const form = new FormData()
  form.append('file', file)
  return api.post<{ filename: string; path: string; rows: number; columns: string[] }>('/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export const train = (body: TrainRequest) => api.post<TrainResponse>('/train', body)
export const getSegments = (version?: string) =>
  api.get<SegmentsResponse>('/segments', { params: version ? { version } : {} })
export const getMetrics = (version?: string) =>
  api.get<MetricsResponse>('/metrics', { params: version ? { version } : {} })
export const getInsights = (version?: string) =>
  api.get<InsightsResponse>('/insights', { params: version ? { version } : {} })
export const predict = (body: PredictRequest, explain?: boolean) =>
  api.post<PredictResponse>('/predict', body, { params: explain ? { explain: 'true' } : {} })

// Analytics
export interface ClusterHeatmapRow {
  cluster_id: number
  cluster_label: string
  [feature: string]: number | string
}

export interface ClusterHeatmapResponse {
  rows: ClusterHeatmapRow[]
  columns: string[]
  model_version?: string
}

export interface CorrelationMatrixResponse {
  matrix: Array<{ feature: string; [col: string]: number | string }>
  columns: string[]
  model_version?: string
}

export interface FeatureDistributionResponse {
  feature: string
  by_cluster: Array<{
    cluster_id: number
    cluster_label: string
    min: number
    q25: number
    median: number
    q75: number
    max: number
    mean: number
    count: number
  }>
  model_version?: string
}

export interface ClusterSizesResponse {
  cluster_ids: number[]
  cluster_labels: string[]
  sizes: number[]
  model_version?: string
}

export interface UmapPoint {
  x: number
  y: number
  cluster_id: number
  cluster_label: string
  trip_frequency?: number
  avg_booking_value?: number
}

export interface UmapScatterResponse {
  points: UmapPoint[]
  model_version?: string
}

export interface ShapClusterFeature {
  feature: string
  importance: number
}

export interface ShapResponse {
  by_cluster: Array<{ cluster_id: number; top_features: ShapClusterFeature[] }>
  model_version?: string
}

export const getClusterHeatmap = (version?: string) =>
  api.get<ClusterHeatmapResponse>('/analytics/cluster-heatmap', { params: version ? { version } : {} })
export const getCorrelation = (version?: string) =>
  api.get<CorrelationMatrixResponse>('/analytics/correlation', { params: version ? { version } : {} })
export const getFeatureDistribution = (feature: string, version?: string) =>
  api.get<FeatureDistributionResponse>('/analytics/feature-distribution', { params: { feature, ...(version ? { version } : {}) } })
export const getClusterSizes = (version?: string) =>
  api.get<ClusterSizesResponse>('/analytics/cluster-sizes', { params: version ? { version } : {} })
export const getUmapScatter = (version?: string) =>
  api.get<UmapScatterResponse>('/analytics/umap-scatter', { params: version ? { version } : {} })
export const getShap = (version?: string) =>
  api.get<ShapResponse>('/analytics/shap', { params: version ? { version } : {} })
