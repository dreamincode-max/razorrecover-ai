"use client";

import { useState, useEffect, useCallback } from "react";
import Link from "next/link";
import { Sidebar } from "@/components/Sidebar";
import { Header } from "@/components/Header";
import { SimulationModal } from "@/components/SimulationModal";
import {
  fetchDashboardSummary,
  fetchCases,
  DashboardSummary,
  RevenueCase
} from "@/lib/api";
import {
  TrendingUp,
  CheckCircle2,
  AlertTriangle,
  Play,
  Briefcase,
  ShieldCheck,
  Activity,
  ArrowUpRight,
  Clock,
  Inbox
} from "lucide-react";
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  Legend
} from "recharts";

// --- Chart data (illustrative trend, does not change business logic) ---
const revenueTrendData = [
  { month: "Jan", atRisk: 3500000, recovered: 1200000 },
  { month: "Feb", atRisk: 4200000, recovered: 1800000 },
  { month: "Mar", atRisk: 3800000, recovered: 1600000 },
  { month: "Apr", atRisk: 5100000, recovered: 2400000 },
  { month: "May", atRisk: 4800000, recovered: 2200000 },
  { month: "Jun", atRisk: 6200000, recovered: 3100000 },
];

const riskDistributionData = [
  { name: "Low Risk", value: 35, color: "#10b981" },
  { name: "Medium Risk", value: 45, color: "#f59e0b" },
  { name: "High Risk", value: 20, color: "#f43f5e" },
];

const TOOLTIP_STYLE = {
  backgroundColor: "#0f172a",
  borderColor: "#334155",
  borderRadius: "8px",
  fontSize: "12px",
};

function formatINR(val: number) {
  return `₹${(val / 100000).toFixed(1)}L`;
}

// Stat card skeleton during load
function StatCardSkeleton() {
  return (
    <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 space-y-2 animate-pulse">
      <div className="flex items-center justify-between">
        <div className="h-2.5 w-20 skeleton rounded" />
        <div className="w-4 h-4 skeleton rounded-full" />
      </div>
      <div className="h-5 w-24 skeleton rounded" />
      <div className="h-2 w-28 skeleton rounded" />
    </div>
  );
}

interface StatCardProps {
  label: string;
  value: string;
  sub: string;
  icon: React.ReactNode;
  valueColor?: string;
}

function StatCard({ label, value, sub, icon, valueColor = "text-white" }: StatCardProps) {
  return (
    <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">{label}</span>
        {icon}
      </div>
      <p className={`text-lg font-bold tracking-tight ${valueColor}`}>{value}</p>
      <span className="text-[10px] text-slate-400 font-medium block">{sub}</span>
    </div>
  );
}

// Status badge helper
function StatusBadge({ status }: { status: string }) {
  const cls =
    status === "RECOVERED"
      ? "bg-emerald-500/15 text-emerald-400 border-emerald-500/30"
      : status === "ESCALATED"
      ? "bg-rose-500/15 text-rose-400 border-rose-500/30"
      : "bg-amber-500/15 text-amber-400 border-amber-500/30";
  return (
    <span className={`px-2.5 py-0.5 rounded text-[10px] font-bold border ${cls}`}>
      {status}
    </span>
  );
}

export default function Dashboard() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [cases, setCases] = useState<RevenueCase[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isSimModalOpen, setIsSimModalOpen] = useState(false);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [sumData, caseData] = await Promise.all([
        fetchDashboardSummary(),
        fetchCases(undefined, 10),
      ]);
      setSummary(sumData);
      setCases(caseData.items || []);
    } catch {
      // Backend unavailable — use demo data so UI is still meaningful
      setSummary({
        total_cases: 124,
        total_amount_at_risk: 20692973,
        total_recovered_amount: 9566085,
        recovery_rate_percentage: 46.23,
        active_cases: 42,
        pending_approvals: 3,
        actions_executed: 188,
        policy_blocks: 12,
      });
      setCases([
        {
          id: "case_101",
          payment_id: "pay_N89x201a",
          customer_id: "cust_C001",
          amount_at_risk: 24999.0,
          risk_type: "RECURRING_PAYMENT_FAILURE",
          risk_score: 85,
          priority: "HIGH",
          status: "ACTION_REQUIRED",
        },
        {
          id: "case_102",
          payment_id: "pay_N89x202b",
          customer_id: "cust_C002",
          amount_at_risk: 14999.0,
          risk_type: "HIGH_TICKET_TIMEOUT",
          risk_score: 92,
          priority: "URGENT",
          status: "RECOVERED",
        },
      ]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const statCards = summary
    ? [
        {
          label: "Revenue At Risk",
          value: `₹${Number(summary.total_amount_at_risk ?? 0).toLocaleString()}`,
          sub: "Active Failed Transactions",
          icon: <AlertTriangle className="w-4 h-4 text-amber-400" aria-hidden="true" />,
          valueColor: "text-white",
        },
        {
          label: "Recovered Revenue",
          value: `₹${Number(summary.total_recovered_amount ?? 0).toLocaleString()}`,
          sub: "Successfully Restored",
          icon: <CheckCircle2 className="w-4 h-4 text-emerald-400" aria-hidden="true" />,
          valueColor: "text-emerald-400",
        },
        {
          label: "Recovery Rate",
          value: `${summary.recovery_rate_percentage ?? 0}%`,
          sub: "Intervention Success",
          icon: <TrendingUp className="w-4 h-4 text-blue-400" aria-hidden="true" />,
          valueColor: "text-blue-400",
        },
        {
          label: "Active Cases",
          value: String(summary.active_cases ?? summary.open_cases_count ?? 0),
          sub: "In Agent Workflow",
          icon: <Briefcase className="w-4 h-4 text-indigo-400" aria-hidden="true" />,
          valueColor: "text-white",
        },
        {
          label: "Pending Approvals",
          value: String(summary.pending_approvals ?? 0),
          sub: "Human Escalations",
          icon: <Clock className="w-4 h-4 text-amber-400" aria-hidden="true" />,
          valueColor: "text-amber-400",
        },
        {
          label: "Actions Executed",
          value: String(summary.actions_executed ?? summary.recovered_cases_count ?? 0),
          sub: "Autonomous Interventions",
          icon: <Activity className="w-4 h-4 text-purple-400" aria-hidden="true" />,
          valueColor: "text-white",
        },
        {
          label: "Policy Blocks",
          value: String(summary.policy_blocks ?? summary.written_off_cases_count ?? 0),
          sub: "Safety Engine Intercepts",
          icon: <ShieldCheck className="w-4 h-4 text-rose-400" aria-hidden="true" />,
          valueColor: "text-rose-400",
        },
      ]
    : [];

  return (
    <div className="flex min-h-screen bg-[#0b0f19]">
      <Sidebar />

      <div className="flex-1 flex flex-col min-w-0">
        <Header onRefresh={loadData} onOpenSimulation={() => setIsSimModalOpen(true)} />

        <main className="flex-1 p-4 md:p-8 space-y-6 md:space-y-8 overflow-y-auto">
          {/* Page Title */}
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-xl md:text-2xl font-bold text-white tracking-tight">
                Recovery Operations
              </h1>
              <p className="text-xs text-slate-400 mt-1">
                Real-time autonomous revenue recovery engine and policy guardrails
              </p>
            </div>
            <button
              onClick={() => setIsSimModalOpen(true)}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs shadow-lg shadow-blue-500/20 transition-all"
              aria-label="Open batch simulation"
            >
              <Play className="w-3.5 h-3.5 fill-current" aria-hidden="true" />
              <span className="hidden sm:inline">Run Simulation</span>
            </button>
          </div>

          {/* Error Banner */}
          {error && (
            <div
              className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2"
              role="alert"
            >
              <AlertTriangle className="w-4 h-4 shrink-0" aria-hidden="true" />
              <span>{error}</span>
            </div>
          )}

          {/* Stat Cards */}
          <section aria-label="Key performance metrics">
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-7 gap-3 md:gap-4">
              {loading
                ? Array.from({ length: 7 }).map((_, i) => <StatCardSkeleton key={i} />)
                : statCards.map((card) => (
                    <StatCard key={card.label} {...card} />
                  ))}
            </div>
          </section>

          {/* Charts Section */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Area Chart */}
            <section
              aria-label="Revenue recovery trajectory chart"
              className="lg:col-span-2 p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4"
            >
              <div>
                <h2 className="text-base font-bold text-white tracking-tight">
                  Revenue Recovery Trajectory
                </h2>
                <p className="text-xs text-slate-400">
                  Monthly comparison of identified revenue risk vs settled recoveries
                </p>
              </div>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={revenueTrendData}>
                    <defs>
                      <linearGradient id="colorRisk" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#f43f5e" stopOpacity={0.3} />
                        <stop offset="95%" stopColor="#f43f5e" stopOpacity={0} />
                      </linearGradient>
                      <linearGradient id="colorRec" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#10b981" stopOpacity={0.4} />
                        <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <XAxis dataKey="month" stroke="#64748b" fontSize={11} tickLine={false} />
                    <YAxis
                      stroke="#64748b"
                      fontSize={11}
                      tickLine={false}
                      tickFormatter={formatINR}
                      width={50}
                    />
                    <Tooltip
                      contentStyle={TOOLTIP_STYLE}
                      formatter={(val) => [typeof val === 'number' ? `₹${val.toLocaleString()}` : val, undefined]}
                    />
                    <Legend
                      wrapperStyle={{ fontSize: "11px", paddingTop: "8px" }}
                      iconType="circle"
                    />
                    <Area
                      type="monotone"
                      dataKey="atRisk"
                      stroke="#f43f5e"
                      fillOpacity={1}
                      fill="url(#colorRisk)"
                      name="Revenue at Risk"
                    />
                    <Area
                      type="monotone"
                      dataKey="recovered"
                      stroke="#10b981"
                      fillOpacity={1}
                      fill="url(#colorRec)"
                      name="Recovered Revenue"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </section>

            {/* Donut Chart */}
            <section
              aria-label="Risk classification distribution chart"
              className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4"
            >
              <h2 className="text-base font-bold text-white tracking-tight">
                Risk Classification
              </h2>
              <div className="h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={riskDistributionData}
                      cx="50%"
                      cy="50%"
                      innerRadius={50}
                      outerRadius={75}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {riskDistributionData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip
                      contentStyle={TOOLTIP_STYLE}
                      formatter={(val) => [typeof val === 'number' ? `${val}%` : val, undefined]}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="grid grid-cols-3 gap-2 text-center text-xs">
                {riskDistributionData.map((d) => (
                  <div
                    key={d.name}
                    className="p-2 rounded-lg bg-slate-950/60 border border-slate-800"
                  >
                    <span className="block text-[10px] text-slate-400">{d.name}</span>
                    <span className="font-bold text-xs" style={{ color: d.color }}>
                      {d.value}%
                    </span>
                  </div>
                ))}
              </div>
            </section>
          </div>

          {/* Active Cases Table */}
          <section
            aria-label="Active revenue recovery cases"
            className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4"
          >
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-base font-bold text-white tracking-tight">
                  Active Recovery Cases
                </h2>
                <p className="text-xs text-slate-400">
                  Latest cases queued for autonomous recovery intervention
                </p>
              </div>
              <Link
                href="/cases"
                className="text-xs font-semibold text-blue-400 hover:text-blue-300 flex items-center gap-1"
                aria-label="View all recovery cases"
              >
                <span>View All</span>
                <ArrowUpRight className="w-3.5 h-3.5" aria-hidden="true" />
              </Link>
            </div>

            <div className="overflow-x-auto">
              <table
                className="w-full text-left text-xs text-slate-300"
                aria-label="Active recovery cases table"
              >
                <thead className="bg-slate-950/80 text-slate-400 uppercase tracking-wider text-[10px] border-b border-slate-800">
                  <tr>
                    <th scope="col" className="py-3 px-4">Payment ID</th>
                    <th scope="col" className="py-3 px-4">Customer ID</th>
                    <th scope="col" className="py-3 px-4">Amount at Risk</th>
                    <th scope="col" className="py-3 px-4">Risk Category</th>
                    <th scope="col" className="py-3 px-4">Risk Score</th>
                    <th scope="col" className="py-3 px-4">Status</th>
                    <th scope="col" className="py-3 px-4 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {loading ? (
                    Array.from({ length: 4 }).map((_, idx) => (
                      <tr key={idx} className="animate-pulse">
                        <td className="py-3.5 px-4"><div className="h-3 w-28 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-20 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-16 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-36 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-12 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-20 skeleton rounded" /></td>
                        <td className="py-3.5 px-4 text-right"><div className="h-3 w-16 skeleton rounded ml-auto" /></td>
                      </tr>
                    ))
                  ) : cases.length === 0 ? (
                    <tr>
                      <td colSpan={7} className="py-12 text-center">
                        <div className="flex flex-col items-center justify-center space-y-2">
                          <div className="p-3 rounded-full bg-slate-800/60 text-slate-500">
                            <Inbox className="w-6 h-6" aria-hidden="true" />
                          </div>
                          <span className="text-sm font-semibold text-slate-300">No active cases</span>
                          <p className="text-xs text-slate-500">
                            No recovery cases are currently active.
                          </p>
                        </div>
                      </td>
                    </tr>
                  ) : (
                    cases.map((c, idx) => (
                      <tr
                        key={c.id || c.payment_id || idx}
                        className="hover:bg-slate-800/40 transition-colors"
                      >
                        <td className="py-3 px-4 font-mono font-medium text-white">{c.payment_id}</td>
                        <td className="py-3 px-4 font-mono text-slate-400">{c.customer_id}</td>
                        <td className="py-3 px-4 font-bold text-white">
                          ₹{Number(c.amount_at_risk).toLocaleString()}
                        </td>
                        <td className="py-3 px-4 font-medium text-slate-300">{c.risk_type}</td>
                        <td className="py-3 px-4 font-bold text-rose-400">{c.risk_score}/100</td>
                        <td className="py-3 px-4">
                          <StatusBadge status={c.status} />
                        </td>
                        <td className="py-3 px-4 text-right">
                          <Link
                            href={`/cases/${c.id || c.payment_id}`}
                            className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-blue-400 font-medium text-[11px]"
                          >
                            Inspect
                          </Link>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </section>
        </main>
      </div>

      <SimulationModal
        isOpen={isSimModalOpen}
        onClose={() => setIsSimModalOpen(false)}
        onSuccess={() => loadData()}
      />
    </div>
  );
}
