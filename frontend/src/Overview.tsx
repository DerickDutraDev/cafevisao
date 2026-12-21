import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  ResponsiveContainer,
  Tooltip,
  CartesianGrid,
} from 'recharts'
import { Analysis, statusNames } from './api'

export default function Overview({ rows }: { rows: Analysis[] }) {
  const days = Array.from({ length: 7 }, (_, i) => {
    const day = new Date()
    day.setDate(day.getDate() - 6 + i)
    const count = rows.filter(
      (row) => new Date(row.created_at).toDateString() === day.toDateString(),
    ).length
    return {
      day: day.toLocaleDateString('pt-BR', {
        day: '2-digit',
        month: '2-digit',
      }),
      count,
    }
  })
  return (
    <div className="charts">
      <section>
        <h2>Envios nos últimos 7 dias</h2>
        <ResponsiveContainer width="100%" height={180}>
          <AreaChart
            data={days}
            margin={{ top: 15, right: 18, left: -26, bottom: 0 }}
          >
            <defs>
              <linearGradient id="fill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#167351" stopOpacity={0.6} />
                <stop offset="100%" stopColor="#167351" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid vertical={false} stroke="#dae5dc" />
            <XAxis
              dataKey="day"
              tickLine={false}
              stroke="#51675c"
              fontSize={11}
            />
            <YAxis
              allowDecimals={false}
              domain={[0, (max: number) => Math.max(1, max)]}
              stroke="#51675c"
              axisLine={false}
              tickLine={false}
              fontSize={11}
            />
            <Tooltip
              contentStyle={{
                background: '#ffffff',
                border: '1px solid #dae5dc',
              }}
            />
            <Area
              isAnimationActive={false}
              dot={{ r: 3, fill: '#167351' }}
              name="Envios"
              type="monotone"
              dataKey="count"
              stroke="#167351"
              strokeWidth={3}
              fill="url(#fill)"
            />
          </AreaChart>
        </ResponsiveContainer>
      </section>
      <section>
        <h2>Situação das análises</h2>
        {Object.entries(statusNames).map(([key, label]) => {
          const count = rows.filter((r) => r.status === key).length
          return (
            <div key={key} className={'stat ' + key}>
              <span>{label}</span>
              <progress
                aria-label={label}
                max={rows.length || 1}
                value={count}
              />
              <b>{count}</b>
            </div>
          )
        })}
      </section>
    </div>
  )
}
