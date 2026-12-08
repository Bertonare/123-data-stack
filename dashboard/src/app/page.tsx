import {
  ChannelMetric,
  ChannelRoiChart,
  ProductMetric,
  ProductsChart,
  RevenueChart,
  TrendPoint,
} from "@/components/DashboardCharts";
import { AlertTriangle, DollarSign, ShoppingBag, TrendingUp, Users } from "lucide-react";

export const dynamic = "force-dynamic";

interface KpiSummary {
  total_gross_revenue: number;
  total_revenue: number;
  total_profit: number;
  total_orders: number;
  active_customers: number;
  avg_order_value: number;
  refund_rate_pct: number;
  revenue_mom_pct: number;
  profit_mom_pct: number;
  orders_mom_pct: number;
}

const API_BASE_URL = process.env.INTERNAL_API_URL ?? "http://api:3001";

async function fetchJson<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`API ${path} returned HTTP ${res.status}`);
  }
  return (await res.json()) as T;
}

export default async function Home() {
  let kpis: KpiSummary | null = null;
  let trendData: TrendPoint[] = [];
  let productsData: ProductMetric[] = [];
  let channelsData: ChannelMetric[] = [];
  let errorMessage: string | null = null;

  try {
    [kpis, trendData, productsData, channelsData] = await Promise.all([
      fetchJson<KpiSummary>("/api/kpis"),
      fetchJson<TrendPoint[]>("/api/trend"),
      fetchJson<ProductMetric[]>("/api/products"),
      fetchJson<ChannelMetric[]>("/api/channels"),
    ]);
  } catch (err) {
    errorMessage =
      err instanceof Error ? err.message : "Unable to reach the 123 Analytics Semantic API";
  }

  const formatCurrency = (val: number) =>
    new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      maximumFractionDigits: 0,
    }).format(val);

  const formatMom = (pct: number) => `${pct >= 0 ? "+" : ""}${pct.toFixed(1)}%`;

  return (
    <main className="min-h-screen bg-[#020617] text-slate-100 p-6 md:p-10 font-sans selection:bg-sky-500/30">
      <div className="max-w-7xl mx-auto space-y-10">
        {/* Header */}
        <header className="flex flex-col md:flex-row md:items-center justify-between gap-6 pb-6 border-b border-slate-800/60 relative">
          <div className="absolute inset-x-0 bottom-0 h-px bg-gradient-to-r from-transparent via-sky-500/50 to-transparent"></div>
          <div>
            <h1 className="font-heading text-4xl md:text-5xl font-extrabold tracking-tight bg-clip-text text-transparent bg-gradient-to-br from-white via-sky-100 to-sky-400 pb-2 drop-shadow-sm">
              123 Analytics
            </h1>
            <p className="text-slate-400 text-sm md:text-base font-medium flex flex-wrap items-center gap-3 mt-1">
              <span className="px-2 py-0.5 rounded-md bg-slate-800/50 border border-slate-700/50 text-sky-400">
                Executive Lakehouse
              </span>
              <span className="w-1.5 h-1.5 rounded-full bg-slate-700"></span>
              <span className="opacity-80">dlt + Parquet + dbt Contracts + Dagster + DuckDB</span>
            </p>
          </div>
          <div className="flex items-center space-x-3 bg-slate-900/60 px-5 py-2.5 rounded-xl border border-slate-700/50 shadow-[0_0_20px_rgba(14,165,233,0.05)] backdrop-blur-xl self-start md:self-auto">
            <span className="flex h-3 w-3 relative">
              <span
                className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${
                  kpis ? "bg-sky-400" : "bg-amber-400"
                }`}
              ></span>
              <span
                className={`relative inline-flex rounded-full h-3 w-3 ${
                  kpis
                    ? "bg-sky-500 shadow-[0_0_10px_rgba(56,189,248,0.6)]"
                    : "bg-amber-500"
                }`}
              ></span>
            </span>
            <span className="text-sm text-slate-200 font-semibold tracking-wide">
              {kpis ? "Gold Lakehouse Live" : "Awaiting Materialization"}
            </span>
          </div>
        </header>

        {errorMessage || !kpis ? (
          <div className="bg-amber-950/30 border border-amber-500/30 rounded-2xl p-6 flex items-start gap-4">
            <AlertTriangle className="w-6 h-6 text-amber-400 shrink-0 mt-0.5" />
            <div>
              <h2 className="font-heading text-lg font-bold text-amber-200">
                Gold Serving Layer Not Published Yet
              </h2>
              <p className="text-slate-300 text-sm mt-1">
                {errorMessage ?? "Run Dagster Materialize All on port 4000 or execute 'make pipeline'."}
              </p>
            </div>
          </div>
        ) : (
          <>
            {/* KPI Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <KpiCard
                title="Net Revenue"
                value={formatCurrency(kpis.total_revenue)}
                icon={<DollarSign className="w-6 h-6 text-sky-400" />}
                trend={formatMom(kpis.revenue_mom_pct)}
                trendLabel="MoM"
                trendUp={kpis.revenue_mom_pct >= 0}
                gradient="from-sky-500/20 to-transparent"
              />
              <KpiCard
                title="Net Profit (Post-Fee)"
                value={formatCurrency(kpis.total_profit)}
                icon={<TrendingUp className="w-6 h-6 text-emerald-400" />}
                trend={formatMom(kpis.profit_mom_pct)}
                trendLabel="MoM"
                trendUp={kpis.profit_mom_pct >= 0}
                gradient="from-emerald-500/20 to-transparent"
              />
              <KpiCard
                title="Total Orders"
                value={kpis.total_orders.toLocaleString()}
                icon={<ShoppingBag className="w-6 h-6 text-indigo-400" />}
                trend={formatMom(kpis.orders_mom_pct)}
                trendLabel="MoM"
                trendUp={kpis.orders_mom_pct >= 0}
                gradient="from-indigo-500/20 to-transparent"
              />
              <KpiCard
                title="Avg Order Value"
                value={formatCurrency(kpis.avg_order_value)}
                icon={<Users className="w-6 h-6 text-purple-400" />}
                trend={`${kpis.refund_rate_pct.toFixed(1)}% refunds`}
                trendLabel={`${kpis.active_customers} active buyers`}
                trendUp={kpis.refund_rate_pct < 10}
                gradient="from-purple-500/20 to-transparent"
              />
            </div>

            {/* Charts */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <RevenueChart data={trendData} />
              <ProductsChart data={productsData} />
            </div>

            <ChannelRoiChart data={channelsData} />
          </>
        )}
      </div>
    </main>
  );
}

function KpiCard({
  title,
  value,
  icon,
  trend,
  trendLabel,
  trendUp,
  gradient,
}: {
  title: string;
  value: string;
  icon: React.ReactNode;
  trend: string;
  trendLabel: string;
  trendUp: boolean;
  gradient: string;
}) {
  return (
    <div className="bg-slate-900/40 p-6 rounded-2xl border border-slate-800/60 shadow-xl backdrop-blur-md relative overflow-hidden group hover:border-slate-700/80 transition-all duration-300 hover:shadow-[0_20px_40px_-15px_rgba(0,0,0,0.5)] hover:-translate-y-1">
      <div
        className={`absolute top-0 right-0 w-40 h-40 bg-gradient-to-bl ${gradient} rounded-full blur-3xl opacity-30 group-hover:opacity-70 transition-opacity duration-700 pointer-events-none`}
      ></div>
      <div className="relative z-10">
        <div className="flex justify-between items-start mb-6">
          <h3 className="font-heading text-slate-400 font-semibold text-xs tracking-wider uppercase">
            {title}
          </h3>
          <div className="p-2.5 bg-slate-800/50 rounded-xl border border-slate-700/50 shadow-inner group-hover:scale-110 transition-transform duration-300 backdrop-blur-sm">
            {icon}
          </div>
        </div>
        <div className="flex flex-col gap-2">
          <span className="font-heading text-3xl font-extrabold text-white tracking-tight drop-shadow-sm">
            {value}
          </span>
          <div className="flex items-center gap-2 mt-1">
            <span
              className={`text-xs font-bold px-2 py-0.5 rounded-md flex items-center gap-1 ${
                trendUp
                  ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                  : "bg-rose-500/10 text-rose-400 border border-rose-500/20"
              }`}
            >
              {trendUp ? "↗" : "↘"} {trend}
            </span>
            <span className="text-slate-500 text-xs font-medium">{trendLabel}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
