import { useState, useCallback } from 'react'
import { motion } from 'framer-motion'
import { uploadCsv } from '../services/api'
import { IconUploadCloud } from '../components/icons'

export default function DataUpload() {
  const [dragActive, setDragActive] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [result, setResult] = useState<{ rows: number; columns: string[] } | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleFile = useCallback(
    async (file: File | null) => {
      if (!file || !file.name.toLowerCase().endsWith('.csv')) {
        setError('Please select a CSV file.')
        return
      }
      setUploading(true)
      setError(null)
      setResult(null)
      try {
        const res = await uploadCsv(file)
        setResult({ rows: res.data.rows, columns: res.data.columns })
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Upload failed')
      } finally {
        setUploading(false)
      }
    },
    []
  )

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDragActive(false)
    const file = e.dataTransfer.files?.[0]
    handleFile(file || null)
  }

  const onDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setDragActive(true)
  }

  const onDragLeave = () => setDragActive(false)

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-primary">Data Upload</h1>
        <p className="text-sm text-gray-600 mt-1">Upload a CSV dataset for segmentation training.</p>
      </div>

      <motion.div
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        className="max-w-xl mx-auto"
      >
        <div
          onDrop={onDrop}
          onDragOver={onDragOver}
          onDragLeave={onDragLeave}
          className={`
            relative rounded-xl border-2 border-dashed p-12 text-center transition-colors
            ${dragActive ? 'border-secondary bg-secondary/5' : 'border-border bg-card'}
            ${uploading ? 'pointer-events-none opacity-70' : 'cursor-pointer'}
          `}
        >
          <input
            type="file"
            accept=".csv"
            className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
            onChange={(e) => handleFile(e.target.files?.[0] ?? null)}
            disabled={uploading}
          />
          <IconUploadCloud />
          <p className="mt-3 text-base font-semibold text-primary">Upload CSV Dataset</p>
          <p className="mt-1 text-sm text-gray-500">or drag and drop</p>
          {uploading && <p className="mt-2 text-sm text-gray-500">Uploading…</p>}
        </div>

        {error && (
          <p className="mt-3 text-sm text-red-600">{error}</p>
        )}

        {result && (
          <div className="mt-6 bg-card border border-border rounded-lg shadow-sm overflow-hidden">
            <p className="text-base font-semibold text-primary px-4 py-3 border-b border-border">
              Dataset preview
            </p>
            <div className="max-h-[300px] overflow-auto">
              <table className="w-full text-sm">
                <thead className="sticky top-0 bg-gray-50 border-b border-border">
                  <tr>
                    <th className="text-left py-2 px-4 font-medium text-gray-700">Rows</th>
                    <th className="text-left py-2 px-4 font-medium text-gray-700">Columns</th>
                  </tr>
                </thead>
                <tbody>
                  <tr className="border-b border-border">
                    <td className="py-2 px-4 text-gray-600">{result.rows}</td>
                    <td className="py-2 px-4 text-gray-600">{result.columns.join(', ')}</td>
                  </tr>
                </tbody>
              </table>
              <p className="px-4 py-2 text-xs text-gray-500 border-t border-border">
                Columns expected for training: trip_frequency, avg_booking_value, destination_diversity,
                avg_session_duration, search_count, booking_lead_time, cancellation_rate,
                device_usage_ratio, seasonal_travel_score.
              </p>
            </div>
          </div>
        )}
      </motion.div>
    </div>
  )
}
