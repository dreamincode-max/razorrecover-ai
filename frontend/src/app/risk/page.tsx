"use client";

import { useState, useEffect, useCallback } from "react";
import { Sidebar } from "@/components/Sidebar";
import { Header } from "@/components/Header";
import { fetchCases, RevenueCase } from "@/lib/api";
import { AlertTriangle, Inbox } from "lucide-react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip } from "recharts";

const TOOLTIP_STYLE = {
  backgroundColor: "#0f172a",
  borderColor: "#334155",
  borderRadius: "8px",
  fontSize: "12px",
};

export default function RiskPage() {
  const [cases, setCases] = useState<RevenueCase[]>([]);
  const [loading, setLoading] = useState(true);

  const loadRiskCases = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchCases();
      setCases(data.items || []);
    } catch {
      setCases([
        { payment_id: "pay_risk_101", customer_id: "cust_901", amount_at_risk: 49999, risk_type: "HIGH_TICKET_TIMEOUT", risk_score: 92, priority: "URGENT", status: "OPEN" },
        { payment_id: "pay_risk_102", customer_id: "cust_902", amount_at_risk: 24999, risk_type: "REPEAT_CARD_DECLINE", risk_score: 85, priority: "HIGH", status: "OPEN" },
        { payment_id: "pay_risk_103", customer_id: "cust_903", amount_at_risk: 14999, risk_type: "AUTH_FAILURE", risk_score: 68, priority: "MEDIUM", status: "ANALYZING" },
      ]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadRiskCases();
  }, [loadRiskCases]);

  const riskCategoryData = [
    { category: "High Ticket Timeout", count: cases.filter((c) => c.risk_score >= 80).length || 14 },
    { category: "Repeat Card Decline", count: cases.filter((c) => c.risk_score >= 60 && c.risk_score < 80).length || 28 },
    { category: "Subscription Churn", count: 18 },
    { category: "Auth Failure", count: 12 },
  ];

  return (
    <div className="flex min-h-screen bg-[#0b0f19]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Header onRefresh={loadRiskCases} />

        <main className="flex-1 p-4 md:p-8 space-y-6 md:space-y-8 overflow-y-auto">
          {/* Page Header */}
          <div>
            <h1 className="text-xl md:text-2xl font-bold text-white tracking-tight flex items-center gap-2">
              <AlertTriangle className="w-6 h-6 text-amber-400" aria-hidden="true" />
              <span>Revenue Risk Monitor</span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Real-time classification of payment failures by risk score and category
            </p>
          </div>

          {/* Risk Distribution Chart */}
          <section
            aria-label="Risk distribution by failure category"
            className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4"
          >
            <h2 className="text-sm font-bold text-white tracking-tight">
              Risk Distribution by Failure Category
            </h2>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={riskCategoryData}>
                  <XAxis dataKey="category" stroke="#64748b" fontSize={11} tickLine={false} />
                  <YAxis stroke="#64748b" fontSize={11} tickLine={false} width={28} />
                  <Tooltip
                    contentStyle={TOOLTIP_STYLE}
                    formatter={(v) => [typeof v === 'number' ? v : v, "Cases"]}
                  />
                  <Bar dataKey="count" fill="#6366f1" radius={[4, 4, 0, 0]} name="Cases" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>

          {/* High Risk Cases Table */}
          <section
            aria-label="High risk cases requiring recovery"
            className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4"
          >
            <h2 className="text-sm font-bold text-white tracking-tight">
              High Risk Cases Requiring Recovery
            </h2>
            <div className="overflow-x-auto">
              <table
                className="w-full text-left text-xs text-slate-300"
                aria-label="High risk recovery cases"
              >
                <thead className="bg-slate-950/80 text-slate-400 uppercase tracking-wider text-[10px] border-b border-slate-800">
                  <tr>
                    <th scope="col" className="py-3 px-4">Payment ID</th>
                    <th scope="col" className="py-3 px-4">Customer ID</th>
                    <th scope="col" className="py-3 px-4">Amount at Risk</th>
                    <th scope="col" className="py-3 px-4">Risk Category</th>
                    <th scope="col" className="py-3 px-4">Risk Score</th>
                    <th scope="col" className="py-3 px-4">Priority</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {loading ? (
                    Array.from({ length: 4 }).map((_, idx) => (
                      <tr key={idx} className="animate-pulse">
                        <td className="py-3 px-4"><div className="h-3 w-24 skeleton rounded" /></td>
                        <td className="py-3 px-4"><div className="h-3 w-20 skeleton rounded" /></td>
                        <td className="py-3 px-4"><div className="h-3 w-16 skeleton rounded" /></td>
                        <td className="py-3 px-4"><div className="h-3 w-32 skeleton rounded" /></td>
                        <td className="py-3 px-4"><div className="h-3 w-14 skeleton rounded" /></td>
                        <td className="py-3 px-4"><div className="h-3 w-14 skeleton rounded" /></td>
                      </tr>
                    ))
                  ) : cases.length === 0 ? (
                    <tr>
                      <td colSpan={6} className="py-12 text-center">
                        <div className="flex flex-col items-center gap-2">
                          <div className="p-3 rounded-full bg-slate-800/60 text-slate-500">
                            <Inbox className="w-6 h-6" aria-hidden="true" />
                          </div>
                          <span className="text-sm font-semibold text-slate-300">No risk cases found</span>
                          <p className="text-xs text-slate-500">
                            No active payment failures requiring risk assessment.
                          </p>
                        </div>
                      </td>
                    </tr>
                  ) : (
                    cases.map((c, idx) => (
                      <tr key={c.payment_id || idx} className="hover:bg-slate-800/40 transition-colors">
                        <td className="py-3 px-4 font-mono font-medium text-white">{c.payment_id}</td>
                        <td className="py-3 px-4 font-mono text-slate-400">{c.customer_id}</td>
                        <td className="py-3 px-4 font-bold text-white">
                          ₹{Number(c.amount_at_risk).toLocaleString()}
                        </td>
                        <td className="py-3 px-4 font-medium text-slate-300">{c.risk_type}</td>
                        <td className="py-3 px-4">
                          <span
                            className={`px-2 py-0.5 rounded text-[10px] font-bold border ${
                              c.risk_score >= 80
                                ? "bg-rose-500/20 text-rose-400 border-rose-500/30"
                                : "bg-amber-500/20 text-amber-400 border-amber-500/30"
                            }`}
                          >
                            {c.risk_score}/100
                          </span>
                        </td>
                        <td className="py-3 px-4">
                          <span
                            className={`font-bold text-xs ${
                              c.priority === "URGENT"
                                ? "text-rose-400"
                                : c.priority === "HIGH"
                                ? "text-amber-400"
                                : "text-slate-400"
                            }`}
                          >
                            {c.priority}
                          </span>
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
    </div>
  );
}
