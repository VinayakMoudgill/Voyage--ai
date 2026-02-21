import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts'

const COLORS = ['#14532D', '#C2410C', '#1E293B', '#4B5563', '#6B7280', '#9CA3AF']

interface SegmentDonutProps {
  segments: Array<{ segment_id: number; name: string; size: number; percentage: number }>
}

export default function SegmentDonut({ segments }: SegmentDonutProps) {
  const data = segments.map((s) => ({
    name: s.name,
    value: s.size,
    percentage: s.percentage,
  }))

  return (
    <div className="w-full h-[280px]">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={90}
            paddingAngle={2}
            dataKey="value"
            label={false}
          >
            {data.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip
            formatter={(value: number, _name: string, props: { payload?: { name: string; percentage?: number } }) => {
              const pct = props.payload?.percentage ?? 0
              const label = props.payload?.name ?? 'Segment'
              return [`${value} travellers (${pct}%)`, label]
            }}
          />
          <Legend
            wrapperStyle={{ paddingTop: 12 }}
            formatter={(value, entry) => {
              const item = data.find((d) => d.name === value)
              return `${value} (${item?.percentage ?? 0}%)`
            }}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  )
}
