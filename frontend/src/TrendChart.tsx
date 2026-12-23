import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { DayCount } from "./api";
import { showDay } from "./stats";

const AXIS = { fill: "var(--color-quiet)", fontSize: 14 };

export function TrendChart({ days }: { days: DayCount[] }) {
  return (
    <div className="h-64">
      <ResponsiveContainer>
        <BarChart data={days} margin={{ top: 8, right: 0, bottom: 0, left: 0 }}>
          <CartesianGrid vertical={false} stroke="var(--color-line)" />
          <XAxis
            dataKey="day"
            tickFormatter={(day) => showDay(day, false)}
            minTickGap={24}
            tick={AXIS}
            tickLine={false}
            axisLine={{ stroke: "var(--color-line)" }}
          />
          {/* The numbers start at the same edge as the title above them. */}
          <YAxis allowDecimals={false} width={40} tick={{ ...AXIS, textAnchor: "start", dx: -32 }} tickLine={false} axisLine={false} />
          <Tooltip
            cursor={{ fill: "var(--color-line)", opacity: 0.5 }}
            isAnimationActive={false}
            content={({ active, payload }) =>
              active && payload?.[0] ? <DayNote day={payload[0].payload} /> : null
            }
          />
          <Bar dataKey="items" fill="var(--color-cobalt)" maxBarSize={28} radius={[4, 4, 0, 0]} isAnimationActive={false} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

/** What appears when you point at a day. */
function DayNote({ day }: { day: DayCount }) {
  return (
    <div className="rounded-lg border border-line bg-panel px-3 py-2">
      <p className="font-medium">{showDay(day.day)}</p>
      <p className="text-sm text-quiet">
        Items hidden: {day.items}
        <br />
        Messages checked: {day.messages}
      </p>
    </div>
  );
}
