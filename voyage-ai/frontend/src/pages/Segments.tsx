import { motion } from 'framer-motion'
import useVoyageData from '../hooks/useVoyageData'
import type { SegmentInfo } from '../services/api'

function SegmentCard({ segment, index }: { segment: SegmentInfo; index: number }) {
  const profile = segment.profile as { feature_means?: Record<string, { mean?: number }> } | undefined
  const featureMeans = profile?.feature_means
  const avgBooking = featureMeans?.avg_booking_value?.mean
  const tripFreq = featureMeans?.trip_frequency?.mean
  const strategy = segment.marketing_suggestions?.[0]

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.05 }}
      whileHover={{ scale: 1.01 }}
      className="bg-card border border-border rounded-lg p-5 shadow-sm"
    >
      <h3 className="text-base font-semibold text-primary">{segment.name}</h3>
      <ul className="mt-2 space-y-1 text-sm text-gray-600">
        {segment.size > 0 && (
          <li>Size: {segment.size} travellers ({segment.percentage}%)</li>
        )}
        {avgBooking != null && (
          <li>Avg booking value: {typeof avgBooking === 'number' ? avgBooking.toFixed(2) : avgBooking}</li>
        )}
        {tripFreq != null && (
          <li>Trip frequency: {typeof tripFreq === 'number' ? tripFreq.toFixed(2) : tripFreq}</li>
        )}
      </ul>
      {strategy && (
        <div className="mt-3 pt-3 border-t border-border">
          <p className="text-xs font-medium text-gray-500 uppercase tracking-wider">
            Suggested strategy
          </p>
          <p className="mt-1 text-sm text-secondary font-medium">{strategy}</p>
        </div>
      )}
    </motion.div>
  )
}

export default function Segments() {
  const { segments, loading, error } = useVoyageData()

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-primary">Segments</h1>
        <p className="text-sm text-gray-600 mt-1">Behavioural segments from the active model.</p>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {loading && <p className="text-sm text-gray-500">Loading…</p>}

      {!loading && segments && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {segments.segments.map((seg, i) => (
            <SegmentCard key={seg.segment_id} segment={seg} index={i} />
          ))}
        </div>
      )}
    </div>
  )
}
