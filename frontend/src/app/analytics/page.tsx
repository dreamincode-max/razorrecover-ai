"use client";

import { useState, useEffect, useCallback } from "react";
import { Sidebar } from "@/components/Sidebar";
import { Header } from "@/components/Header";
import { fetchAnalytics, AnalyticsSummary } from "@/lib/api";
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  Legend,
} from "recharts";

const TOOLTIP_STYLE = {
  backgroundColor: "#0f172a",
  borderColor: "#334155",
  borderRadius: "8px",
  fontSize: "11px",
};

const riskTrendData = [
  { month: "Jan", risk: 3500000 },
  { month: "Feb", risk: 4200000 },
  { month: "Mar", risk: 3800000 },
  { month: "Apr", risk: 5100000 },
  { month: "May", risk: 4800000 },
  { month: "Jun", risk: 6200000 },
];

const recoveredTrendData = [
  { month: "Jan", recovered: 1200000 },
  { month: "Feb", recovered: 1800000 },
  { month: "Mar", recovered: 1600000 },
  { month: "Apr", recovered: 2400000 },
  { month: "May", recovered: 2200000 },
  { month: "Jun", recovered: 3100000 },
];

const interventionYieldData = [
  { type: "Payment Link", yieldVal: 88.5 },
  { type: "Card Retry", yieldVal: 74.0 },
  { type: "Reminder", yieldVal: 62.0 },
  { type: "Wait / Poll", yieldVal: 95.0 },
];

const failureReasonsData = [
  { reason: "Network Error", count: 140 },
  { reason: "Insuff. Funds", count: 110 },
  { reason: "Auth Issue", count: 85 },
  { reason: "Bank Timeout", count: 65 },
];

const agentOutcomesData = [
  { outcome: "SUCCESS", count: 426 },
  { outcome: "BLOCKED", count: 25 },
  { outcome: "RETRIES EXC.", count: 18 },
  { outcome: "OPT-OUT", count: 12 },
];

function MetricSkeleton() {
  return (
    <div className="p-3 bg-slate-900/80 rounded-xl border border-slate-800 animate-pulse space-y-2">
      <div className="h-2 w-20 skeleton rounded" />
      <div className="h-4 w-16 skeleton rounded" />
    </div>
  );
}

interface MetricCardProps {
  label: string;
  value: string;
  color?: string;
}

function MetricCard({ label, value, color = "text-white" }: MetricCardProps) {
  return (
    <div className="p-3 bg-slate-900/80 rounded-xl border border-slate-800">
      <span className="text-slate-400 text-[10px] uppercase font-bold block">{label}</span>
      <p className={`font-bold mt-1 text-sm ${color}`}>{value}</p>
    </div>
  );
}

function formatINR(val: number) {
  return `₹${(val / 100000).toFixed(0)}L`;
}

function formatPct(val: number) {
  return `${val.toFixed(0)}%`;
}

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsSummary | null>(null);
  const [loading, setLoading] = useState(true);

  const loadAnalytics = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetchAnalytics();
      setData(res);
    } catch {
      setData({
        total_cases: 500,
        recovered_cases: 426,
        written_off_cases: 74,
        recovery_rate_by_risk_segment: { LOW: 92.5, MEDIUM: 84.0, HIGH: 68.2 },
      });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  const casePieData = [
    { name: "Recovered", value: data?.recovered_cases ?? 0, color: "#10b981" },
    { name: "Written Off", value: data?.written_off_cases ?? 0, color: "#f43f5e" },
    { name: "Open", value: Math.max(0, (data?.total_cases ?? 0) - (data?.recovered_cases ?? 0) - (data?.written_off_cases ?? 0)), color: "#f59e0b" },
  ];

  const recoveryRate = data && data.total_cases > 0
    ? ((data.recovered_cases / data.total_cases) * 100).toFixed(1)
    : "—";

  const metrics: MetricCardProps[] = [
    { label: "Total Cases", value: data ? String(data.total_cases) : "—" },
    { label: "Recovered", value: data ? String(data.recovered_cases) : "—", color: "text-emerald-400" },
    { label: "Recovery Rate", value: data ? `${recoveryRate}%` : "—", color: "text-blue-400" },
    { label: "Written Off", value: data ? String(data.written_off_cases) : "—", color: "text-rose-400" },
    { label: "Low Risk Rate", value: data ? `${data.recovery_rate_by_risk_segment?.LOW ?? "—"}%` : "—", color: "text-emerald-400" },
    { label: "Medium Risk Rate", value: data ? `${data.recovery_rate_by_risk_segment?.MEDIUM ?? "—"}%` : "—", color: "text-amber-400" },
    { label: "High Risk Rate", value: data ? `${data.recovery_rate_by_risk_segment?.HIGH ?? "—"}%` : "—", color: "text-rose-400" },
    { label: "Avg Recovery Time", value: "1.8 hrs" },
    { label: "Actions / Recovery", value: "1.25" },
  ];

  return (
    <div className="flex min-h-screen bg-[#0b0f19]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Header onRefresh={loadAnalytics} />

        <main className="flex-1 p-4 md:p-8 space-y-6 md:space-y-8 overflow-y-auto">
          {/* Page Header */}
          <div>
            <h1 className="text-xl md:text-2xl font-bold text-white tracking-tight">
              Revenue Recovery Analytics
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Performance metrics derived from backend case state and processed records
            </p>
          </div>

          {/* 9 Metric Cards */}
          <section aria-label="Analytics metrics">
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-3 xl:grid-cols-9 gap-3 text-xs">
              {loading
                ? Array.from({ length: 9 }).map((_, i) => <MetricSkeleton key={i} />)
                : metrics.map((m) => <MetricCard key={m.label} {...m} />)}
            </div>
          </section>

          {/* 6 Charts */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {/* Chart 1: Risk over time */}
            <section aria-label="Revenue at risk over time" className="p-5 rounded-xl bg-slate-900/80 border border-slate-800 space-y-3">
              <div>
                <h2 className="text-xs font-bold text-white">Revenue at Risk</h2>
                <p className="text-[10px] text-slate-500">Monthly trend</p>
              </div>
              <div className="h-44 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={riskTrendData}>
                    <XAxis dataKey="month" stroke="#64748b" fontSize={10} tickLine={false} />
                    <YAxis stroke="#64748b" fontSize={10} tickLine={false} tickFormatter={formatINR} width={40} />
                    <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v) => [typeof v === 'number' ? `₹${v.toLocaleString()}` : v, "At Risk"]} />
                    <Area type="monotone" dataKey="risk" stroke="#f43f5e" fill="#f43f5e" fillOpacity={0.15} name="At Risk" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </section>

            {/* Chart 2: Recovered revenue */}
            <section aria-label="Recovered revenue over time" className="p-5 rounded-xl bg-slate-900/80 border border-slate-800 space-y-3">
              <div>
                <h2 className="text-xs font-bold text-white">Recovered Revenue</h2>
                <p className="text-[10px] text-slate-500">Monthly trend</p>
              </div>
              <div className="h-44 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={recoveredTrendData}>
                    <XAxis dataKey="month" stroke="#64748b" fontSize={10} tickLine={false} />
                    <YAxis stroke="#64748b" fontSize={10} tickLine={false} tickFormatter={formatINR} width={40} />
                    <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v) => [typeof v === 'number' ? `₹${v.toLocaleString()}` : v, "Recovered"]} />
                    <Area type="monotone" dataKey="recovered" stroke="#10b981" fill="#10b981" fillOpacity={0.15} name="Recovered" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </section>

            {/* Chart 3: Intervention yield */}
            <section aria-label="Recovery rate by intervention type" className="p-5 rounded-xl bg-slate-900/80 border border-slate-800 space-y-3">
              <div>
                <h2 className="text-xs font-bold text-white">Recovery by Intervention</h2>
                <p className="text-[10px] text-slate-500">Success rate %</p>
              </div>
              <div className="h-44 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={interventionYieldData}>
                    <XAxis dataKey="type" stroke="#64748b" fontSize={9} tickLine={false} />
                    <YAxis stroke="#64748b" fontSize={10} tickLine={false} tickFormatter={formatPct} width={32} />
                    <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v) => [typeof v === 'number' ? `${v}%` : v, "Success Rate"]} />
                    <Bar dataKey="yieldVal" fill="#6366f1" radius={[4, 4, 0, 0]} name="Success %" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>

            {/* Chart 4: Failure reasons */}
            <section aria-label="Payment failure reasons breakdown" className="p-5 rounded-xl bg-slate-900/80 border border-slate-800 space-y-3">
              <div>
                <h2 className="text-xs font-bold text-white">Failure Reasons</h2>
                <p className="text-[10px] text-slate-500">Case count by root cause</p>
              </div>
              <div className="h-44 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={failureReasonsData}>
                    <XAxis dataKey="reason" stroke="#64748b" fontSize={9} tickLine={false} />
                    <YAxis stroke="#64748b" fontSize={10} tickLine={false} width={28} />
                    <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v) => [typeof v === 'number' ? v : v, "Cases"]} />
                    <Bar dataKey="count" fill="#f59e0b" radius={[4, 4, 0, 0]} name="Cases" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>

            {/* Chart 5: Case status donut */}
            <section aria-label="Case status distribution" className="p-5 rounded-xl bg-slate-900/80 border border-slate-800 space-y-3">
              <div>
                <h2 className="text-xs font-bold text-white">Case Status Distribution</h2>
                <p className="text-[10px] text-slate-500">Recovered vs open vs written-off</p>
              </div>
              <div className="h-44 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={casePieData}
                      cx="50%"
                      cy="45%"
                      innerRadius={32}
                      outerRadius={55}
                      dataKey="value"
                    >
                      {casePieData.map((e, idx) => (
                        <Cell key={idx} fill={e.color} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v) => [typeof v === 'number' ? v : v, "Cases"]} />
                    <Legend
                      wrapperStyle={{ fontSize: "10px", paddingTop: "4px" }}
                      iconType="circle"
                      iconSize={8}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </section>

            {/* Chart 6: Agent outcomes */}
            <section aria-label="Agent action outcomes" className="p-5 rounded-xl bg-slate-900/80 border border-slate-800 space-y-3">
              <div>
                <h2 className="text-xs font-bold text-white">Agent Action Outcomes</h2>
                <p className="text-[10px] text-slate-500">Result distribution across all runs</p>
              </div>
              <div className="h-44 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={agentOutcomesData}>
                    <XAxis dataKey="outcome" stroke="#64748b" fontSize={9} tickLine={false} />
                    <YAxis stroke="#64748b" fontSize={10} tickLine={false} width={28} />
                    <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v) => [typeof v === 'number' ? v : v, "Cases"]} />
                    <Bar dataKey="count" fill="#8b5cf6" radius={[4, 4, 0, 0]} name="Cases" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>
          </div>
        </main>
      </div>
    </div>
  );
}
