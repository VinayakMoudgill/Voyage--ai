import { useState, useCallback } from 'react'
import { motion } from 'framer-motion'
import { train, type TrainRequest } from '../services/api'

export default function ModelTraining() {
  const [algorithm, setAlgorithm] = useState('kmeans')
  const [scaler, setScaler] = useState('robust')
  const [useUmap, setUseUmap] = useState(true)
  const [autoClusters, setAutoClusters] = useState(false)
  const [nClusters, setNClusters] = useState(4)
  const [status, setStatus] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [logs, setLogs] = useState<string[]>([])
  const [error, setError] = useState<string | null>(null)

  const addLog = useCallback((msg: string) => {
    setLogs((prev) => [...prev, `[${new Date().toLocaleTimeString()}] ${msg}`])
  }, [])

  const handleTrain = useCallback(async () => {
    setLoading(true)
    setError(null)
    setLogs([])
    setStatus('Starting…')
    addLog('Preparing training request…')

    const body: TrainRequest = {
      algorithm,
      scaler,
      use_umap: useUmap,
      n_clusters: autoClusters ? undefined : nClusters,
    }

    try {
      addLog(`Algorithm: ${algorithm}, Scaler: ${scaler}, UMAP: ${useUmap}`)
      const res = await train(body)
      setStatus(res.data.status)
      addLog(res.data.message)
      if (res.data.model_version) addLog(`Model version: ${res.data.model_version}`)
      if (res.data.status === 'completed') {
        addLog('Training completed successfully.')
      } else if (res.data.status === 'failed') {
        setError(res.data.message)
      }
    } catch (e: unknown) {
      const msg =
        e && typeof e === 'object' && 'response' in e && e.response && typeof e.response === 'object' && 'data' in e.response && e.response.data && typeof e.response.data === 'object' && 'detail' in e.response.data
          ? String((e.response.data as { detail: unknown }).detail)
          : e instanceof Error
            ? e.message
            : 'Training failed'
      setError(msg)
      addLog(`Error: ${msg}`)
    } finally {
      setLoading(false)
      setStatus(null)
    }
  }, [algorithm, scaler, useUmap, autoClusters, nClusters, addLog])

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-primary">Model Training</h1>
        <p className="text-sm text-gray-600 mt-1">Configure and run clustering training.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-6 bg-card border border-border rounded-lg p-6 shadow-sm"
        >
          <h2 className="text-lg font-medium text-primary">Configuration</h2>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Algorithm</label>
            <select
              value={algorithm}
              onChange={(e) => setAlgorithm(e.target.value)}
              className="w-full rounded-lg border border-border bg-white px-3 py-2 text-sm text-primary"
            >
              <option value="kmeans">K-Means</option>
              <option value="gmm">GMM</option>
              <option value="dbscan">DBSCAN</option>
              <option value="hierarchical">Hierarchical</option>
              <option value="spectral">Spectral</option>
              <option value="dec">DEC</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Scaler</label>
            <select
              value={scaler}
              onChange={(e) => setScaler(e.target.value)}
              className="w-full rounded-lg border border-border bg-white px-3 py-2 text-sm text-primary"
            >
              <option value="robust">Robust</option>
              <option value="standard">Standard</option>
            </select>
          </div>

          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={useUmap}
              onChange={(e) => setUseUmap(e.target.checked)}
              className="rounded border-border text-secondary"
            />
            <span className="text-sm text-gray-700">Use UMAP for 2D embedding</span>
          </label>

          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={autoClusters}
              onChange={(e) => setAutoClusters(e.target.checked)}
              className="rounded border-border text-secondary"
            />
            <span className="text-sm text-gray-700">Auto-select number of clusters</span>
          </label>

          {!autoClusters && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Number of clusters
              </label>
              <input
                type="range"
                min={2}
                max={12}
                value={nClusters}
                onChange={(e) => setNClusters(parseInt(e.target.value, 10))}
                className="w-full"
              />
              <p className="text-sm text-gray-500 mt-1">{nClusters} clusters</p>
            </div>
          )}

          <div className="flex justify-end pt-4">
            <button
              type="button"
              onClick={handleTrain}
              disabled={loading}
              className="px-4 py-2 rounded-lg bg-secondary text-white text-sm font-medium hover:bg-secondary/90 disabled:opacity-50"
            >
              {loading ? 'Training…' : 'Train'}
            </button>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.05 }}
          className="space-y-4"
        >
          <div className="bg-card border border-border rounded-lg p-4 shadow-sm">
            <h2 className="text-base font-semibold text-primary mb-2">Training status</h2>
            {loading && (
              <div className="w-full h-2 bg-gray-100 rounded-full overflow-hidden">
                <motion.div
                  className="h-full bg-secondary"
                  initial={{ width: '0%' }}
                  animate={{ width: '70%' }}
                  transition={{ duration: 1.5, repeat: Infinity, repeatReverse: true }}
                />
              </div>
            )}
            {status && <p className="text-sm text-gray-600 mt-2">{status}</p>}
            {!loading && !status && (
              <p className="text-sm text-gray-500">Idle. Start a training run to see progress.</p>
            )}
          </div>

          <div className="bg-card border border-border rounded-lg p-4 shadow-sm">
            <h2 className="text-base font-semibold text-primary mb-2">Training logs</h2>
            <div className="h-48 overflow-auto bg-gray-50 rounded border border-border p-3 font-mono text-xs text-gray-700">
              {logs.length === 0 ? (
                <p className="text-gray-400">Logs will appear here.</p>
              ) : (
                logs.map((line, i) => (
                  <div key={i} className="whitespace-pre-wrap break-all">
                    {line}
                  </div>
                ))
              )}
            </div>
          </div>

          {error && (
            <p className="text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg p-3">
              {error}
            </p>
          )}
        </motion.div>
      </div>
    </div>
  )
}
