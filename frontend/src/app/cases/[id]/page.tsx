"use client";

import { useState, useEffect, useCallback, use } from "react";
import { Sidebar } from "@/components/Sidebar";
import { Header } from "@/components/Header";
import { fetchCaseById, fetchCaseAuditLogs, RevenueCase, AuditLogItem } from "@/lib/api";
import { Briefcase, ArrowLeft, RefreshCw, CheckCircle2, Clock, Inbox } from "lucide-react";
import Link from "next/link";

interface PageParams {
  id: string;
}

// Determine timeline node status based on case status
function getTimelineStatus(caseStatus: string | undefined, nodeIndex: number): "COMPLETED" | "PENDING" | "SKIPPED" {
  if (caseStatus === "RECOVERED") return "COMPLETED";
  if (caseStatus === "ESCALATED") {
    // Escalated cases complete up through policy check (node 4), then escalate
    return nodeIndex <= 4 ? "COMPLETED" : "PENDING";
  }
  // For OPEN / ACTION_REQUIRED: complete detection & diagnosis, rest pending
  if (nodeIndex <= 1) return "COMPLETED";
  return "PENDING";
}

const TIMELINE_NODES = [
  { name: "Detection", desc: "Classified payment failure and assessed revenue risk" },
  { name: "Diagnosis", desc: "LLM root-cause classification with confidence scoring" },
  { name: "Prediction", desc: "ML recovery probability score per intervention type" },
  { name: "Strategy", desc: "Optimal action selected by expected value calculation" },
  { name: "Policy Check", desc: "Deterministic financial policy guardrail validation" },
  { name: "Execution", desc: "Recovery action dispatched via payment gateway API" },
  { name: "Verification", desc: "Post-action settlement state confirmed" },
  { name: "Outcome", desc: "Case closed and result logged to audit trail" },
];

function FieldSkeleton() {
  return (
    <div className="p-3 bg-slate-950/80 rounded-lg border border-slate-800 animate-pulse space-y-2">
      <div className="h-2 w-16 skeleton rounded" />
      <div className="h-3 w-24 skeleton rounded" />
    </div>
  );
}

export default function CaseDetailsPage({ params }: { params: Promise<PageParams> }) {
  const resolvedParams = use(params);
  const caseId = resolvedParams.id;

  const [caseData, setCaseData] = useState<RevenueCase | null>(null);
  const [auditLogs, setAuditLogs] = useState<AuditLogItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadCaseDetails = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchCaseById(caseId);
      setCaseData(data);
      const logs = await fetchCaseAuditLogs(caseId);
      setAuditLogs(logs.items || []);
    } catch {
      // Backend unavailable — use illustrative demo data
      setCaseData({
        id: caseId,
        payment_id: "pay_demo_789012",
        customer_id: "cust_sub_445566",
        subscription_id: "sub_pro_monthly",
        amount_at_risk: 24999.0,
        risk_type: "RECURRING_PAYMENT_FAILURE",
        risk_score: 88,
        priority: "HIGH",
        status: "RECOVERED",
        created_at: new Date().toISOString(),
      });
      setAuditLogs([
        { entity_type: "CASE", entity_id: caseId, event_type: "CASE_DETECTED", performed_by: "DetectorAgent", timestamp: new Date(Date.now() - 300000).toISOString() },
        { entity_type: "CASE", entity_id: caseId, event_type: "POLICY_ALLOWED", performed_by: "PolicyEngine", timestamp: new Date(Date.now() - 200000).toISOString() },
        { entity_type: "CASE", entity_id: caseId, event_type: "ACTION_EXECUTED", performed_by: "RazorpayProvider", timestamp: new Date(Date.now() - 100000).toISOString() },
      ]);
    } finally {
      setLoading(false);
    }
  }, [caseId]);

  useEffect(() => {
    loadCaseDetails();
  }, [loadCaseDetails]);

  const rawScore = caseData ? (caseData.risk_score ?? caseData.recovery_health_score) : null;
  const scoreVal = rawScore != null ? Math.round(Number(rawScore)) : null;
  const rawRiskType = caseData ? (caseData.risk_type || caseData.current_stage || (caseData.subscription_id ? "SUBSCRIPTION_FAILURE" : "PAYMENT_FAILURE")) : "—";
  const formattedRiskType = typeof rawRiskType === "string" ? rawRiskType.replace(/_/g, " ") : rawRiskType;
  const priorityVal = caseData
    ? (caseData.priority || (scoreVal != null ? (scoreVal >= 90 ? "CRITICAL" : scoreVal >= 70 ? "HIGH" : scoreVal >= 40 ? "MEDIUM" : "LOW") : "—"))
    : "—";

  const fields = caseData
    ? [
        { label: "Customer ID", value: caseData.customer_id, mono: true },
        { label: "Payment ID", value: caseData.payment_id, mono: true },
        { label: "Subscription ID", value: caseData.subscription_id || "—", mono: true },
        { label: "Amount at Risk", value: `₹${Number(caseData.amount_at_risk).toLocaleString()}`, color: "text-white font-bold" },
        { label: "Risk Score", value: scoreVal != null ? `${scoreVal}/100` : "—", color: "text-rose-400 font-bold" },
        { label: "Risk Type", value: formattedRiskType, mono: false },
        { label: "Priority", value: priorityVal },
        { label: "Status", value: caseData.status },
        {
          label: "Created",
          value: caseData.created_at
            ? new Date(caseData.created_at).toLocaleString()
            : "—",
        },
      ]
    : [];

  return (
    <div className="flex min-h-screen bg-[#0b0f19]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Header onRefresh={loadCaseDetails} />

        <main className="flex-1 p-4 md:p-8 space-y-6 md:space-y-8 overflow-y-auto">
          {/* Page Header */}
          <div className="flex items-center justify-between gap-4">
            <div className="flex items-center gap-4 min-w-0">
              <Link
                href="/cases"
                className="p-2 rounded-lg bg-slate-900 border border-slate-800 text-slate-400 hover:text-white flex-shrink-0"
                aria-label="Back to cases list"
              >
                <ArrowLeft className="w-4 h-4" aria-hidden="true" />
              </Link>
              <div className="min-w-0">
                <h1 className="text-xl md:text-2xl font-bold text-white tracking-tight flex items-center gap-3 flex-wrap">
                  Case Investigation
                  <span className="font-mono text-blue-400 text-base">{caseId}</span>
                </h1>
                <p className="text-xs text-slate-400 mt-0.5">
                  Decisions, timeline, and policy audit for this recovery case
                </p>
              </div>
            </div>
            <button
              onClick={loadCaseDetails}
              disabled={loading}
              aria-busy={loading}
              aria-label="Refresh case data"
              className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-xs font-medium text-slate-300 hover:text-white flex-shrink-0"
            >
              <RefreshCw
                className={`w-3.5 h-3.5 ${loading ? "animate-spin text-blue-400" : ""}`}
                aria-hidden="true"
              />
              <span className="hidden sm:inline">Refresh</span>
            </button>
          </div>

          {/* Case Summary Fields */}
          <section
            aria-label="Case investigation summary"
            className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4"
          >
            <h2 className="text-base font-bold text-white tracking-tight flex items-center gap-2 border-b border-slate-800 pb-3">
              <Briefcase className="w-4 h-4 text-blue-400" aria-hidden="true" />
              <span>Case Summary</span>
            </h2>
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-3">
              {loading
                ? Array.from({ length: 9 }).map((_, i) => <FieldSkeleton key={i} />)
                : fields.map((f) => (
                    <div key={f.label} className="p-3 bg-slate-950/80 rounded-lg border border-slate-800">
                      <span className="text-[10px] uppercase font-bold text-slate-400 block">{f.label}</span>
                      <p className={`text-xs mt-1 ${f.mono ? "font-mono text-white" : f.color || "text-slate-300"}`}>
                        {f.value}
                      </p>
                    </div>
                  ))}
            </div>
          </section>

          {/* Agent Decision Timeline */}
          <section
            aria-label="Agent decision timeline"
            className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4"
          >
            <h2 className="text-base font-bold text-white tracking-tight">Agent Decision Timeline</h2>
            <div className="relative border-l-2 border-blue-500/40 ml-4 space-y-5 py-2">
              {TIMELINE_NODES.map((node, idx) => {
                const status = getTimelineStatus(caseData?.status, idx);
                const isCompleted = status === "COMPLETED";
                const isPending = status === "PENDING";

                return (
                  <div key={node.name} className="relative pl-6">
                    <div
                      className={`absolute -left-[9px] top-1 w-4 h-4 rounded-full border-2 border-slate-900 flex items-center justify-center ${
                        isCompleted ? "bg-blue-500" : isPending ? "bg-slate-700" : "bg-slate-800"
                      }`}
                      aria-hidden="true"
                    >
                      <div className="w-1.5 h-1.5 rounded-full bg-white" />
                    </div>
                    <div className="p-3 rounded-lg bg-slate-950/70 border border-slate-800 flex items-center justify-between gap-3">
                      <div>
                        <span className="text-xs font-bold text-white tracking-tight">
                          {idx + 1}. {node.name}
                        </span>
                        <p className="text-xs text-slate-400 mt-0.5">{node.desc}</p>
                      </div>
                      {isCompleted ? (
                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 shrink-0 flex items-center gap-1">
                          <CheckCircle2 className="w-3 h-3" aria-hidden="true" /> Done
                        </span>
                      ) : (
                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-700/40 text-slate-400 border border-slate-700/60 shrink-0 flex items-center gap-1">
                          <Clock className="w-3 h-3" aria-hidden="true" /> Pending
                        </span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </section>

          {/* Audit Logs */}
          <section
            aria-label="Case audit trail"
            className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4"
          >
            <h2 className="text-base font-bold text-white tracking-tight">Audit Trail</h2>
            <div className="overflow-x-auto">
              <table
                className="w-full text-left text-xs text-slate-300"
                aria-label="Case audit log entries"
              >
                <thead className="bg-slate-950/80 text-slate-400 uppercase tracking-wider text-[10px] border-b border-slate-800">
                  <tr>
                    <th scope="col" className="py-3 px-4">Entity Type</th>
                    <th scope="col" className="py-3 px-4">Entity ID</th>
                    <th scope="col" className="py-3 px-4">Event</th>
                    <th scope="col" className="py-3 px-4">Performed By</th>
                    <th scope="col" className="py-3 px-4">Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {loading ? (
                    Array.from({ length: 3 }).map((_, idx) => (
                      <tr key={idx} className="animate-pulse">
                        <td className="py-3 px-4"><div className="h-3 w-16 skeleton rounded" /></td>
                        <td className="py-3 px-4"><div className="h-3 w-28 skeleton rounded" /></td>
                        <td className="py-3 px-4"><div className="h-3 w-36 skeleton rounded" /></td>
                        <td className="py-3 px-4"><div className="h-3 w-24 skeleton rounded" /></td>
                        <td className="py-3 px-4"><div className="h-3 w-20 skeleton rounded" /></td>
                      </tr>
                    ))
                  ) : auditLogs.length === 0 ? (
                    <tr>
                      <td colSpan={5} className="py-10 text-center">
                        <div className="flex flex-col items-center gap-2">
                          <div className="p-3 rounded-full bg-slate-800/60 text-slate-500">
                            <Inbox className="w-5 h-5" aria-hidden="true" />
                          </div>
                          <span className="text-sm font-semibold text-slate-300">No audit entries</span>
                          <p className="text-xs text-slate-500">No audit logs have been recorded for this case yet.</p>
                        </div>
                      </td>
                    </tr>
                  ) : (
                    auditLogs.map((log, idx) => (
                      <tr key={log.id || idx} className="hover:bg-slate-800/40 transition-colors">
                        <td className="py-3 px-4 font-mono text-slate-400">{log.entity_type}</td>
                        <td className="py-3 px-4 font-mono text-white font-medium">{log.entity_id}</td>
                        <td className="py-3 px-4 font-bold text-emerald-400">{log.event_type.replace(/_/g, " ")}</td>
                        <td className="py-3 px-4 font-medium text-slate-300">{log.performed_by}</td>
                        <td className="py-3 px-4 text-slate-400 font-mono">
                          {log.timestamp
                            ? new Date(log.timestamp).toLocaleTimeString()
                            : "—"}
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
