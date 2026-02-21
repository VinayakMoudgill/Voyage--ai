import { useState, useCallback, useEffect } from 'react'
import {
  getSegments,
  getMetrics,
  getInsights,
  type SegmentsResponse,
  type MetricsResponse,
  type InsightsResponse,
} from '../services/api'

export function useVoyageData(version?: string | null) {
  const [segments, setSegments] = useState<SegmentsResponse | null>(null)
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null)
  const [insights, setInsights] = useState<InsightsResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const refetch = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [s, m, i] = await Promise.all([
        getSegments(version || undefined),
        getMetrics(version || undefined),
        getInsights(version || undefined),
      ])
      setSegments(s.data)
      setMetrics(m.data)
      setInsights(i.data)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load data')
      setSegments(null)
      setMetrics(null)
      setInsights(null)
    } finally {
      setLoading(false)
    }
  }, [version])

  useEffect(() => {
    refetch()
  }, [refetch])

  return { segments, metrics, insights, loading, error, refetch }
}

export default useVoyageData
