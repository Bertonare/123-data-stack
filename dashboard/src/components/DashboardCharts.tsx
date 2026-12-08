"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip as RechartsTooltip,
  XAxis,
  YAxis,
} from "recharts";

export interface TrendPoint {
  month: string;
  total_orders: number;
  gross_revenue: number;
  revenue: number;
  profit: number;
}

export interface ProductMetric {
  product_id: string;
  product_name: string;
  category: string;
  revenue: number;
  units_sold: number;
  margin_pct: number;
}

export interface ChannelMetric {
  marketing_channel: string;
  total_sessions: number;
  add_to_cart_sessions: number;
  checkout_sessions: number;
  converted_sessions: number;
  conversion_rate_pct: number;
  total_orders: number;
  net_revenue_usd: number;
  net_profit_usd: number;
}

export function RevenueChart({ data }: { data: TrendPoint[] }) {
  const formattedData = data.map((d) => {
    const date = new Date(d.month);
    return {
      ...d,
      monthFormatted: date.toLocaleDateString("en-US", {
        month: "short",
        year: "numeric",
        timeZone: "UTC",
      }),
    };
  });

  return (
    <div className="h-[400px] w-full bg-slate-900/40 rounded-2xl p-6 border border-slate-800/60 shadow-xl backdrop-blur-md relative overflow-hidden group hover:border-slate-700/80 transition-all duration-300 hover:shadow-2xl hover:-translate-y-1">
      <div className="absolute top-0 right-0 w-64 h-64 bg-sky-500/10 rounded-full blur-3xl opacity-50 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none"></div>
      <h3 className="font-heading text-slate-200 mb-6 font-bold text-xl tracking-wide relative z-10 flex items-center gap-2">
        Net Revenue &amp; Profit Trend
        <span className="text-xs font-normal text-sky-400 bg-sky-400/10 px-2 py-0.5 rounded-md">
          Monthly Gold
        </span>
      </h3>
      <div className="h-[300px] relative z-10">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={formattedData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
            <XAxis
              dataKey="monthFormatted"
              stroke="#64748b"
              fontSize={12}
              tickLine={false}
              axisLine={false}
              tickMargin={12}
            />
            <YAxis
              stroke="#64748b"
              fontSize={12}
              tickLine={false}
              axisLine={false}
              tickFormatter={(value: number) => `$${Math.round(value / 1000)}k`}
              tickMargin={12}
            />
            <RechartsTooltip
              contentStyle={{
                backgroundColor: "rgba(15, 23, 42, 0.92)",
                border: "1px solid rgba(51, 65, 85, 0.5)",
                borderRadius: "12px",
                boxShadow: "0 20px 25px -5px rgb(0 0 0 / 0.3)",
                backdropFilter: "blur(8px)",
              }}
              itemStyle={{ fontWeight: 600, fontFamily: "var(--font-inter)" }}
              labelStyle={{ color: "#94a3b8", marginBottom: "4px", fontFamily: "var(--font-inter)" }}
              cursor={{ stroke: "#334155", strokeWidth: 1, strokeDasharray: "4 4" }}
            />
            <defs>
              <linearGradient id="colorRevenueLine" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor="#38bdf8" />
                <stop offset="100%" stopColor="#818cf8" />
              </linearGradient>
            </defs>
            <Line
              type="monotone"
              dataKey="revenue"
              name="Net Revenue"
              stroke="url(#colorRevenueLine)"
              strokeWidth={3.5}
              dot={{ fill: "#0f172a", strokeWidth: 2, r: 4, stroke: "#38bdf8" }}
              activeDot={{ r: 6, fill: "#38bdf8", stroke: "#bae6fd", strokeWidth: 2 }}
              animationDuration={1200}
            />
            <Line
              type="monotone"
              dataKey="profit"
              name="Net Profit"
              stroke="#34d399"
              strokeWidth={2.5}
              dot={{ fill: "#0f172a", strokeWidth: 2, r: 3, stroke: "#34d399" }}
              activeDot={{ r: 5, fill: "#34d399" }}
              animationDuration={1200}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export function ProductsChart({ data }: { data: ProductMetric[] }) {
  return (
    <div className="h-[400px] w-full bg-slate-900/40 rounded-2xl p-6 border border-slate-800/60 shadow-xl backdrop-blur-md relative overflow-hidden group hover:border-slate-700/80 transition-all duration-300 hover:shadow-2xl hover:-translate-y-1">
      <div className="absolute top-0 right-0 w-64 h-64 bg-indigo-500/10 rounded-full blur-3xl opacity-50 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none"></div>
      <h3 className="font-heading text-slate-200 mb-6 font-bold text-xl tracking-wide relative z-10 flex items-center gap-2">
        Top Products by Net Revenue
        <span className="text-xs font-normal text-indigo-400 bg-indigo-400/10 px-2 py-0.5 rounded-md">
          Top 5
        </span>
      </h3>
      <div className="h-[300px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" margin={{ left: 20, right: 20 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" horizontal={true} vertical={false} />
            <XAxis
              type="number"
              stroke="#94a3b8"
              fontSize={12}
              tickLine={false}
              axisLine={false}
              tickFormatter={(value: number) => `$${Math.round(value / 1000)}k`}
            />
            <YAxis
              dataKey="product_name"
              type="category"
              stroke="#94a3b8"
              fontSize={11}
              tickLine={false}
              axisLine={false}
              width={150}
            />
            <RechartsTooltip
              cursor={{ fill: "#1e293b" }}
              contentStyle={{
                backgroundColor: "#0f172a",
                border: "1px solid #1e293b",
                borderRadius: "12px",
              }}
              itemStyle={{ color: "#818cf8", fontWeight: 600 }}
              labelStyle={{ color: "#94a3b8" }}
            />
            <defs>
              <linearGradient id="colorRevenue" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor="#4f46e5" stopOpacity={0.85} />
                <stop offset="100%" stopColor="#818cf8" stopOpacity={1} />
              </linearGradient>
            </defs>
            <Bar dataKey="revenue" name="Net Revenue ($)" fill="url(#colorRevenue)" radius={[0, 6, 6, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export function ChannelRoiChart({ data }: { data: ChannelMetric[] }) {
  return (
    <div className="w-full bg-slate-900/40 rounded-2xl p-6 border border-slate-800/60 shadow-xl backdrop-blur-md relative overflow-hidden">
      <h3 className="font-heading text-slate-200 mb-6 font-bold text-xl tracking-wide flex items-center gap-2">
        Channel Attribution &amp; Conversion Funnel
        <span className="text-xs font-normal text-emerald-400 bg-emerald-400/10 px-2 py-0.5 rounded-md">
          Shopify + Stripe + Clickstream
        </span>
      </h3>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-center">
        <div className="h-[260px]">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data} margin={{ left: 10, right: 10 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
              <XAxis
                dataKey="marketing_channel"
                stroke="#94a3b8"
                fontSize={12}
                tickLine={false}
                axisLine={false}
              />
              <YAxis
                stroke="#94a3b8"
                fontSize={12}
                tickLine={false}
                axisLine={false}
                tickFormatter={(value: number) => `$${Math.round(value / 1000)}k`}
              />
              <RechartsTooltip
                cursor={{ fill: "#1e293b" }}
                contentStyle={{
                  backgroundColor: "#0f172a",
                  border: "1px solid #1e293b",
                  borderRadius: "12px",
                }}
              />
              <Bar dataKey="net_revenue_usd" name="Net Revenue ($)" fill="#38bdf8" radius={[6, 6, 0, 0]} />
              <Bar dataKey="net_profit_usd" name="Net Profit ($)" fill="#34d399" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left text-slate-300">
            <thead className="text-xs uppercase text-slate-400 border-b border-slate-800">
              <tr>
                <th className="py-2 pr-4">Channel</th>
                <th className="py-2 px-3 text-right">Sessions</th>
                <th className="py-2 px-3 text-right">Orders</th>
                <th className="py-2 px-3 text-right">Conv %</th>
                <th className="py-2 pl-3 text-right">Net Profit</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {data.map((row) => (
                <tr key={row.marketing_channel} className="hover:bg-slate-800/30">
                  <td className="py-2.5 pr-4 font-medium text-white">{row.marketing_channel}</td>
                  <td className="py-2.5 px-3 text-right">{row.total_sessions.toLocaleString()}</td>
                  <td className="py-2.5 px-3 text-right">{row.total_orders.toLocaleString()}</td>
                  <td className="py-2.5 px-3 text-right text-sky-400 font-semibold">
                    {row.conversion_rate_pct.toFixed(1)}%
                  </td>
                  <td className="py-2.5 pl-3 text-right text-emerald-400 font-semibold">
                    ${Math.round(row.net_profit_usd).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
