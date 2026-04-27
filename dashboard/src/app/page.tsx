
import { RevenueChart, ProductsChart } from '@/components/DashboardCharts';
import { DollarSign, ShoppingBag, TrendingUp, Users } from 'lucide-react';

export const dynamic = 'force-dynamic';

export default async function Home() {
  // Fetch KPIs
  const kpiRes = await fetch('http://localhost:3001/api/kpis', { cache: 'no-store' });
  const kpis = await kpiRes.json();

  // Fetch Revenue Trend
  const trendRes = await fetch('http://localhost:3001/api/trend', { cache: 'no-store' });
  const trendData = await trendRes.json();

  // Fetch Top Products
  const productsRes = await fetch('http://localhost:3001/api/products', { cache: 'no-store' });
  const productsData = await productsRes.json();

  const formatCurrency = (val: number) => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(val);

  return (
    <main className="min-h-screen bg-[#020617] text-slate-100 p-6 md:p-10 font-sans selection:bg-sky-500/30">
      <div className="max-w-7xl mx-auto space-y-10">
        
        {/* Header */}
        <header className="flex flex-col md:flex-row md:items-center justify-between gap-6 pb-6 border-b border-slate-800/60 relative">
          <div className="absolute inset-x-0 bottom-0 h-px bg-gradient-to-r from-transparent via-sky-500/50 to-transparent"></div>
          <div>
            <h1 className="font-heading text-4xl md:text-5xl font-extrabold tracking-tight bg-clip-text text-transparent bg-gradient-to-br from-white via-sky-100 to-sky-400 pb-2 drop-shadow-sm">
              Nexus Analytics
            </h1>
            <p className="text-slate-400 text-sm md:text-base font-medium flex items-center gap-3 mt-1">
              <span className="px-2 py-0.5 rounded-md bg-slate-800/50 border border-slate-700/50 text-sky-400">Executive Dashboard</span>
              <span className="w-1.5 h-1.5 rounded-full bg-slate-700"></span>
              <span className="opacity-80">Modern Data Stack</span>
            </p>
          </div>
          <div className="flex items-center space-x-3 bg-slate-900/60 px-5 py-2.5 rounded-xl border border-slate-700/50 shadow-[0_0_20px_rgba(14,165,233,0.05)] backdrop-blur-xl self-start md:self-auto hover:bg-slate-800/60 transition-colors duration-300">
            <span className="flex h-3 w-3 relative">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-sky-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-3 w-3 bg-sky-500 shadow-[0_0_10px_rgba(56,189,248,0.6)]"></span>
            </span>
            <span className="text-sm text-slate-200 font-semibold tracking-wide">Pipeline Active</span>
          </div>
        </header>

        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <KpiCard 
            title="Total Revenue" 
            value={formatCurrency(kpis.total_revenue)} 
            icon={<DollarSign className="w-6 h-6 text-sky-400" />}
            trend="+12.5%" 
            trendUp={true}
            gradient="from-sky-500/20 to-transparent"
          />
          <KpiCard 
            title="Total Profit" 
            value={formatCurrency(kpis.total_profit)} 
            icon={<TrendingUp className="w-6 h-6 text-emerald-400" />}
            trend="+18.2%" 
            trendUp={true}
            gradient="from-emerald-500/20 to-transparent"
          />
          <KpiCard 
            title="Total Orders" 
            value={kpis.total_orders.toLocaleString()} 
            icon={<ShoppingBag className="w-6 h-6 text-indigo-400" />}
            trend="+5.4%" 
            trendUp={true}
            gradient="from-indigo-500/20 to-transparent"
          />
          <KpiCard 
            title="Avg Order Value" 
            value={formatCurrency(kpis.avg_order_value)} 
            icon={<Users className="w-6 h-6 text-purple-400" />}
            trend="-2.1%" 
            trendUp={false}
            gradient="from-purple-500/20 to-transparent"
          />
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <RevenueChart data={trendData} />
          <ProductsChart data={productsData} />
        </div>

      </div>
    </main>
  );
}

function KpiCard({ title, value, icon, trend, trendUp, gradient }: { title: string, value: string, icon: React.ReactNode, trend: string, trendUp: boolean, gradient: string }) {
  return (
    <div className="bg-slate-900/40 p-6 rounded-2xl border border-slate-800/60 shadow-xl backdrop-blur-md relative overflow-hidden group hover:border-slate-700/80 transition-all duration-300 hover:shadow-[0_20px_40px_-15px_rgba(0,0,0,0.5)] hover:-translate-y-1">
      <div className={`absolute top-0 right-0 w-40 h-40 bg-gradient-to-bl ${gradient} rounded-full blur-3xl opacity-30 group-hover:opacity-70 transition-opacity duration-700 pointer-events-none`}></div>
      <div className="relative z-10">
        <div className="flex justify-between items-start mb-6">
          <h3 className="font-heading text-slate-400 font-semibold text-xs tracking-wider uppercase">{title}</h3>
          <div className="p-2.5 bg-slate-800/50 rounded-xl border border-slate-700/50 shadow-inner group-hover:scale-110 transition-transform duration-300 backdrop-blur-sm">
            {icon}
          </div>
        </div>
        <div className="flex flex-col gap-2">
          <span className="font-heading text-3xl font-extrabold text-white tracking-tight drop-shadow-sm">{value}</span>
          <div className="flex items-center gap-2 mt-1">
            <span className={`text-xs font-bold px-2 py-0.5 rounded-md flex items-center gap-1 ${trendUp ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-rose-500/10 text-rose-400 border border-rose-500/20'}`}>
              {trendUp ? '↗' : '↘'} {trend}
            </span>
            <span className="text-slate-500 text-xs font-medium">vs last month</span>
          </div>
        </div>
      </div>
    </div>
  );
}
