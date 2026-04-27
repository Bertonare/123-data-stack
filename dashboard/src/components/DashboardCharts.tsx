"use client";

import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer,
  BarChart, Bar
} from 'recharts';

export function RevenueChart({ data }: { data: any[] }) {
  // Format the date for the chart
  const formattedData = data.map(d => {
    const date = new Date(d.month);
    return {
      ...d,
      monthFormatted: date.toLocaleDateString('en-US', { month: 'short', year: 'numeric' })
    };
  });

  return (
    <div className="h-[400px] w-full bg-slate-900/40 rounded-2xl p-6 border border-slate-800/60 shadow-xl backdrop-blur-md relative overflow-hidden group hover:border-slate-700/80 transition-all duration-300 hover:shadow-2xl hover:-translate-y-1">
      <div className="absolute top-0 right-0 w-64 h-64 bg-sky-500/10 rounded-full blur-3xl opacity-50 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none"></div>
      <h3 className="font-heading text-slate-200 mb-6 font-bold text-xl tracking-wide relative z-10 flex items-center gap-2">
        Revenue Trend
        <span className="text-xs font-normal text-sky-400 bg-sky-400/10 px-2 py-0.5 rounded-md">YTD</span>
      </h3>
      <div className="h-[300px] relative z-10">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={formattedData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
            <XAxis dataKey="monthFormatted" stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} tickMargin={12} />
            <YAxis stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} tickFormatter={(value) => `$${(value/1000)}k`} tickMargin={12} />
            <RechartsTooltip 
              contentStyle={{ backgroundColor: 'rgba(15, 23, 42, 0.9)', border: '1px solid rgba(51, 65, 85, 0.5)', borderRadius: '12px', boxShadow: '0 20px 25px -5px rgb(0 0 0 / 0.3)', backdropFilter: 'blur(8px)' }}
              itemStyle={{ color: '#38bdf8', fontWeight: 600, fontFamily: 'var(--font-inter)' }}
              labelStyle={{ color: '#94a3b8', marginBottom: '4px', fontFamily: 'var(--font-inter)' }}
              cursor={{ stroke: '#334155', strokeWidth: 1, strokeDasharray: '4 4' }}
            />
            <defs>
              <linearGradient id="colorRevenueLine" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor="#38bdf8" />
                <stop offset="100%" stopColor="#818cf8" />
              </linearGradient>
            </defs>
            <Line type="monotone" dataKey="revenue" name="Revenue" stroke="url(#colorRevenueLine)" strokeWidth={4} dot={{ fill: '#0f172a', strokeWidth: 2, r: 4, stroke: '#38bdf8' }} activeDot={{ r: 6, fill: '#38bdf8', stroke: '#bae6fd', strokeWidth: 2 }} animationDuration={1500} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export function ProductsChart({ data }: { data: any[] }) {
  return (
    <div className="h-[400px] w-full bg-slate-900/40 rounded-2xl p-6 border border-slate-800/60 shadow-xl backdrop-blur-md relative overflow-hidden group hover:border-slate-700/80 transition-all duration-300 hover:shadow-2xl hover:-translate-y-1">
      <div className="absolute top-0 right-0 w-64 h-64 bg-indigo-500/10 rounded-full blur-3xl opacity-50 group-hover:opacity-100 transition-opacity duration-700 pointer-events-none"></div>
      <h3 className="font-heading text-slate-200 mb-6 font-bold text-xl tracking-wide relative z-10 flex items-center gap-2">
        Top Products by Revenue
        <span className="text-xs font-normal text-indigo-400 bg-indigo-400/10 px-2 py-0.5 rounded-md">Top 5</span>
      </h3>
      <div className="h-[300px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" margin={{ left: 20, right: 20 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" horizontal={true} vertical={false} />
            <XAxis type="number" stroke="#94a3b8" fontSize={12} tickLine={false} axisLine={false} tickFormatter={(value) => `$${(value/1000)}k`} />
            <YAxis dataKey="product_name" type="category" stroke="#94a3b8" fontSize={12} tickLine={false} axisLine={false} width={120} />
            <RechartsTooltip 
              cursor={{fill: '#1e293b'}}
              contentStyle={{ backgroundColor: '#0f172a', border: '1px solid #1e293b', borderRadius: '12px' }}
              itemStyle={{ color: '#818cf8', fontWeight: 600 }}
              labelStyle={{ color: '#94a3b8' }}
            />
            <Bar dataKey="revenue" name="Revenue" fill="url(#colorRevenue)" radius={[0, 6, 6, 0]}>
              {/* Gradient for bars */}
              <defs>
                <linearGradient id="colorRevenue" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" stopColor="#4f46e5" stopOpacity={0.8}/>
                  <stop offset="100%" stopColor="#818cf8" stopOpacity={1}/>
                </linearGradient>
              </defs>
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
