import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import type { EquityPoint } from "../types";

type EquityCurveChartProps = {
  points: EquityPoint[];
};

function EquityCurveChart({ points }: EquityCurveChartProps): JSX.Element {
  return (
    <section className="animate-rise rounded-2xl border border-slate-200 bg-card/90 p-5 shadow-panel">
      <div className="mb-4 flex items-end justify-between">
        <h2 className="text-lg font-semibold text-ink">Equity Curve</h2>
        <p className="text-xs uppercase tracking-[0.15em] text-slate-500">Closed Trades Sequence</p>
      </div>
      <div className="h-72 w-full">
        <ResponsiveContainer>
          <AreaChart data={points} margin={{ top: 14, right: 10, left: 0, bottom: 4 }}>
            <defs>
              <linearGradient id="equityGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#0d7663" stopOpacity={0.45} />
                <stop offset="100%" stopColor="#0d7663" stopOpacity={0.03} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="#e2e8f0" strokeDasharray="4 4" />
            <XAxis dataKey="label" stroke="#64748b" tickLine={false} axisLine={false} />
            <YAxis stroke="#64748b" tickLine={false} axisLine={false} width={88} />
            <Tooltip
              contentStyle={{
                borderRadius: 12,
                border: "1px solid #d0d8e4",
                backgroundColor: "#fff"
              }}
            />
            <Area type="monotone" dataKey="equity" stroke="#0d7663" strokeWidth={2.25} fill="url(#equityGradient)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}

export default EquityCurveChart;
