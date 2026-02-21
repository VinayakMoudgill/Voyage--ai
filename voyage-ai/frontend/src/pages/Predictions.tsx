import { useState, useCallback } from 'react'
import { motion } from 'framer-motion'
import { predict, type PredictRequest, type PredictResponse } from '../services/api'

const FEATURE_KEYS: (keyof PredictRequest)[] = [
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

const defaultForm: PredictRequest = {
  trip_frequency: 2,
  avg_booking_value: 800,
  destination_diversity: 0.5,
  avg_session_duration: 400,
  search_count: 12,
  booking_lead_time: 21,
  cancellation_rate: 0.08,
  device_usage_ratio: 0.65,
  seasonal_travel_score: 0.5,
}

export default function Predictions() {
  const [form, setForm] = useState<PredictRequest>(defaultForm)
  const [result, setResult] = useState<PredictResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handlePredict = useCallback(async () => {
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const res = await predict(form, true)
      setResult(res.data)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Prediction failed')
    } finally {
      setLoading(false)
    }
  }, [form])

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-primary">Predictions</h1>
        <p className="text-sm text-gray-600 mt-1">Predict segment for a traveller from feature values.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-card border border-border rounded-lg p-6 shadow-sm"
        >
          <h2 className="text-lg font-medium text-primary mb-4">Traveller input</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {FEATURE_KEYS.map((key) => (
              <div key={key}>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {key.replace(/_/g, ' ')}
                </label>
                <input
                  type="number"
                  step={
                    key.includes('diversity') || key.includes('rate') || key.includes('ratio') || key.includes('score')
                      ? 0.01
                      : 1
                  }
                  min={0}
                  max={
                    key.includes('diversity') || key.includes('rate') || key.includes('ratio') || key.includes('score')
                      ? 1
                      : undefined
                  }
                  value={form[key]}
                  onChange={(e) =>
                    setForm((f) => ({ ...f, [key]: parseFloat(e.target.value) || 0 }))
                  }
                  className="w-full rounded-lg border border-border bg-white px-3 py-2 text-sm text-primary"
                />
              </div>
            ))}
          </div>
          <button
            type="button"
            onClick={handlePredict}
            disabled={loading}
            className="mt-4 px-4 py-2 rounded-lg bg-secondary text-white text-sm font-medium hover:bg-secondary/90 disabled:opacity-50"
          >
            {loading ? 'Predicting…' : 'Predict'}
          </button>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.05 }}
          className="space-y-4"
        >
          {error && (
            <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
              {error}
            </div>
          )}

          {result && (
            <>
              <div className="bg-card border border-border rounded-lg p-6 shadow-sm">
                <h2 className="text-base font-semibold text-primary mb-2">Predicted segment</h2>
                <p className="text-2xl font-semibold text-secondary">{result.segment_name}</p>
                {result.confidence != null && (
                  <div className="mt-4">
                    <p className="text-xs font-medium text-gray-500 mb-1">Confidence</p>
                    <div className="w-full h-2 bg-gray-100 rounded-full overflow-hidden">
                      <motion.div
                        className="h-full bg-secondary"
                        initial={{ width: 0 }}
                        animate={{ width: `${result.confidence * 100}%` }}
                        transition={{ duration: 0.5 }}
                      />
                    </div>
                    <p className="text-sm text-gray-600 mt-1">
                      {(result.confidence * 100).toFixed(1)}%
                    </p>
                  </div>
                )}
              </div>

              {result.shap_values && Object.keys(result.shap_values).length > 0 && (
                <div className="bg-card border border-border rounded-lg p-6 shadow-sm">
                  <h2 className="text-base font-semibold text-primary mb-3">
                    Feature contribution (SHAP)
                  </h2>
                  <div className="space-y-2">
                    {Object.entries(result.shap_values)
                      .sort(([, a], [, b]) => Math.abs(b) - Math.abs(a))
                      .slice(0, 8)
                      .map(([name, value]) => (
                        <div key={name} className="flex items-center gap-2 text-sm">
                          <span className="w-40 truncate text-gray-700">
                            {name.replace(/_/g, ' ')}
                          </span>
                          <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
                            <div
                              className="h-full bg-accent"
                              style={{
                                width: `${Math.min(100, Math.abs(value) * 50)}%`,
                                marginLeft: value < 0 ? 'auto' : 0,
                              }}
                            />
                          </div>
                          <span
                            className={
                              value >= 0 ? 'text-secondary' : 'text-accent'
                            }
                          >
                            {value.toFixed(3)}
                          </span>
                        </div>
                      ))}
                  </div>
                </div>
              )}
            </>
          )}
        </motion.div>
      </div>
    </div>
  )
}
