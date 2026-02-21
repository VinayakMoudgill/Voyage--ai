import { useMemo } from 'react'
import { ScatterChart, Scatter, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts'

const COLORS = ['#14532D', '#C2410C', '#1E293B', '#4B5563', '#6B7280', '#9CA3AF']

interface ClusterScatterProps {
  embedding: number[][]
  labels: number[]
  segments: Array<{ segment_id: number; name: string }>
}

export default function ClusterScatter({ embedding, labels, segments }: ClusterScatterProps) {
  const series = useMemo(() => {
    const byLabel: Record<number, Array<{ x: number; y: number }>> = {}
    embedding.forEach((pt, i) => {
      const lbl = labels[i] ?? -1
      if (lbl < 0) return
      if (!byLabel[lbl]) byLabel[lbl] = []
      byLabel[lbl].push({ x: pt[0], y: pt[1] })
    })
    return segments
      .map((s) => ({
        ...s,
        color: COLORS[s.segment_id % COLORS.length],
        data: byLabel[s.segment_id] ?? [],
      }))
      .filter((s) => s.data.length > 0)
  }, [embedding, labels, segments])

  return (
    <div className="w-full h-[360px]">
      <ResponsiveContainer width="100%" height="100%">
        <ScatterChart margin={{ top: 16, right: 16, bottom: 52, left: 24 }}>
          <XAxis type="number" dataKey="x" name="UMAP 1" tick={{ fontSize: 11 }} />
          <YAxis type="number" dataKey="y" name="UMAP 2" tick={{ fontSize: 11 }} />
          <Tooltip cursor={{ strokeDasharray: '3 3' }} />
          <Legend wrapperStyle={{ paddingTop: 16 }} />
          {series.map((s) => (
            <Scatter
              key={s.segment_id}
              name={s.name}
              data={s.data}
              fill={s.color}
              fillOpacity={0.7}
              stroke={s.color}
            />
          ))}
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  )
}
