"use client";

import { useState, useEffect, useCallback, useMemo } from "react";
import { Sidebar } from "@/components/Sidebar";
import { Header } from "@/components/Header";
import { fetchCaseAuditLogs, AuditLogItem } from "@/lib/api";
import { Search, ChevronLeft, ChevronRight, Inbox, ShieldCheck, X } from "lucide-react";

const EVENT_TYPE_LABELS: Record<string, string> = {
  ALL: "All Events",
  CASE_DETECTED: "Case Detected",
  DIAGNOSIS_COMPLETED: "Diagnosis",
  ML_PREDICTION_GENERATED: "ML Prediction",
  POLICY_EVALUATED_ALLOWED: "Policy Allowed",
  POLICY_EVALUATED_BLOCKED: "Policy Blocked",
  ACTION_EXECUTED: "Action Executed",
  POST_ACTION_VERIFIED: "Post-Action Verify",
};

const EVENT_TYPE_KEYS = Object.keys(EVENT_TYPE_LABELS);

export default function AuditPage() {
  const [logs, setLogs] = useState<AuditLogItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [eventTypeFilter, setEventTypeFilter] = useState("ALL");
  const [currentPage, setCurrentPage] = useState(1);
  const pageSize = 10;

  const loadAuditLogs = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchCaseAuditLogs("case_demo_audit_all");
      setLogs(data.items || []);
    } catch {
      setLogs([
        { id: "log_1", entity_type: "CASE", entity_id: "pay_N89x201a", event_type: "CASE_DETECTED", performed_by: "DetectorAgent", timestamp: new Date(Date.now() - 360000).toISOString() },
        { id: "log_2", entity_type: "CASE", entity_id: "pay_N89x201a", event_type: "DIAGNOSIS_COMPLETED", performed_by: "DiagnosticianAgent", timestamp: new Date(Date.now() - 300000).toISOString() },
        { id: "log_3", entity_type: "CASE", entity_id: "pay_N89x201a", event_type: "ML_PREDICTION_GENERATED", performed_by: "PredictorService", timestamp: new Date(Date.now() - 240000).toISOString() },
        { id: "log_4", entity_type: "CASE", entity_id: "pay_N89x201a", event_type: "POLICY_EVALUATED_ALLOWED", performed_by: "FinancialPolicyEngine", timestamp: new Date(Date.now() - 180000).toISOString() },
        { id: "log_5", entity_type: "CASE", entity_id: "pay_N89x201a", event_type: "ACTION_EXECUTED", performed_by: "RazorpayProvider", timestamp: new Date(Date.now() - 120000).toISOString() },
        { id: "log_6", entity_type: "CASE", entity_id: "pay_N89x201a", event_type: "POST_ACTION_VERIFIED", performed_by: "VerifierService", timestamp: new Date(Date.now() - 60000).toISOString() },
      ]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAuditLogs();
  }, [loadAuditLogs]);

  const filteredLogs = useMemo(() => {
    const q = searchQuery.toLowerCase();
    return logs.filter((log) => {
      const matchesSearch =
        log.entity_id.toLowerCase().includes(q) ||
        log.event_type.toLowerCase().includes(q) ||
        log.performed_by.toLowerCase().includes(q);
      const matchesEvent = eventTypeFilter === "ALL" || log.event_type === eventTypeFilter;
      return matchesSearch && matchesEvent;
    });
  }, [logs, searchQuery, eventTypeFilter]);

  const totalPages = Math.ceil(filteredLogs.length / pageSize) || 1;
  const paginatedLogs = useMemo(() => {
    const start = (currentPage - 1) * pageSize;
    return filteredLogs.slice(start, start + pageSize);
  }, [filteredLogs, currentPage]);

  const clearSearch = () => {
    setSearchQuery("");
    setCurrentPage(1);
  };

  const eventBadgeColor = (event: string) => {
    if (event.includes("BLOCKED")) return "text-rose-400";
    if (event.includes("ALLOWED") || event.includes("VERIFIED") || event.includes("COMPLETED"))
      return "text-emerald-400";
    if (event.includes("DETECTED") || event.includes("EXECUTED"))
      return "text-blue-400";
    return "text-slate-300";
  };

  return (
    <div className="flex min-h-screen bg-[#0b0f19]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Header onRefresh={loadAuditLogs} />

        <main className="flex-1 p-4 md:p-8 space-y-6 overflow-y-auto">
          {/* Page Header */}
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div>
              <h1 className="text-xl md:text-2xl font-bold text-white tracking-tight flex items-center gap-2">
                <ShieldCheck className="w-6 h-6 text-emerald-400" aria-hidden="true" />
                <span>Financial Audit Trail</span>
              </h1>
              <p className="text-xs text-slate-400 mt-1">
                Immutable ledger of every recovery intervention and policy decision
              </p>
            </div>

            {/* Filter Controls */}
            <div className="flex flex-wrap items-center gap-3">
              <div className="relative">
                <Search
                  className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2"
                  aria-hidden="true"
                />
                <input
                  type="search"
                  placeholder="Search entity, agent, event…"
                  value={searchQuery}
                  onChange={(e) => {
                    setSearchQuery(e.target.value);
                    setCurrentPage(1);
                  }}
                  aria-label="Search audit logs"
                  className="bg-slate-900 border border-slate-800 rounded-lg pl-8 pr-8 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 focus-visible:ring-2 focus-visible:ring-blue-500/40 w-52"
                />
                {searchQuery && (
                  <button
                    onClick={clearSearch}
                    className="absolute right-2 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300"
                    aria-label="Clear search"
                  >
                    <X className="w-3 h-3" aria-hidden="true" />
                  </button>
                )}
              </div>

              <select
                value={eventTypeFilter}
                onChange={(e) => {
                  setEventTypeFilter(e.target.value);
                  setCurrentPage(1);
                }}
                aria-label="Filter by event type"
                className="bg-slate-900 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-300 focus:outline-none focus:border-blue-500 focus-visible:ring-2 focus-visible:ring-blue-500/40"
              >
                {EVENT_TYPE_KEYS.map((t) => (
                  <option key={t} value={t}>
                    {EVENT_TYPE_LABELS[t]}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Audit Log Table */}
          <div className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4">
            <div className="overflow-x-auto">
              <table
                className="w-full text-left text-xs text-slate-300"
                aria-label="Financial audit log"
              >
                <thead className="bg-slate-950/80 text-slate-400 uppercase tracking-wider text-[10px] border-b border-slate-800">
                  <tr>
                    <th scope="col" className="py-3 px-4">Entity Type</th>
                    <th scope="col" className="py-3 px-4">Entity / Case ID</th>
                    <th scope="col" className="py-3 px-4">Event</th>
                    <th scope="col" className="py-3 px-4">Performed By</th>
                    <th scope="col" className="py-3 px-4">Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {loading ? (
                    Array.from({ length: 5 }).map((_, idx) => (
                      <tr key={idx} className="animate-pulse">
                        <td className="py-3.5 px-4"><div className="h-3 w-16 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-28 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-36 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-24 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-20 skeleton rounded" /></td>
                      </tr>
                    ))
                  ) : paginatedLogs.length === 0 ? (
                    <tr>
                      <td colSpan={5} className="py-12 text-center">
                        <div className="flex flex-col items-center justify-center space-y-2">
                          <div className="p-3 rounded-full bg-slate-800/60 text-slate-500">
                            <Inbox className="w-6 h-6" aria-hidden="true" />
                          </div>
                          <span className="text-sm font-semibold text-slate-300">No matching audit logs</span>
                          <p className="text-xs text-slate-500 max-w-xs">
                            {searchQuery
                              ? `No logs match "${searchQuery}".`
                              : "No logs match the selected event filter."}
                          </p>
                          {searchQuery && (
                            <button
                              onClick={clearSearch}
                              className="text-xs text-blue-400 hover:text-blue-300 underline underline-offset-2"
                            >
                              Clear search
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ) : (
                    paginatedLogs.map((log, idx) => (
                      <tr key={log.id || idx} className="hover:bg-slate-800/40 transition-colors">
                        <td className="py-3.5 px-4 font-mono text-slate-400">{log.entity_type}</td>
                        <td className="py-3.5 px-4 font-mono text-white font-medium">{log.entity_id}</td>
                        <td className={`py-3.5 px-4 font-bold ${eventBadgeColor(log.event_type)}`}>
                          {(EVENT_TYPE_LABELS[log.event_type] || log.event_type.replace(/_/g, " "))}
                        </td>
                        <td className="py-3.5 px-4 font-medium text-slate-300">{log.performed_by}</td>
                        <td className="py-3.5 px-4 text-slate-400 font-mono">
                          {log.timestamp
                            ? new Date(log.timestamp).toLocaleString()
                            : "—"}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            {!loading && filteredLogs.length > 0 && (
              <div className="flex items-center justify-between border-t border-slate-800/80 pt-4 text-xs text-slate-400">
                <span>
                  Showing{" "}
                  <span className="text-white font-medium">
                    {(currentPage - 1) * pageSize + 1}–
                    {Math.min(currentPage * pageSize, filteredLogs.length)}
                  </span>{" "}
                  of <span className="text-white font-medium">{filteredLogs.length}</span> entries
                </span>
                <div className="flex items-center gap-2">
                  <button
                    disabled={currentPage === 1}
                    onClick={() => setCurrentPage((p) => Math.max(p - 1, 1))}
                    className="p-1.5 rounded bg-slate-800 text-slate-300 hover:text-white disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                    aria-label="Previous page"
                  >
                    <ChevronLeft className="w-4 h-4" aria-hidden="true" />
                  </button>
                  <span className="font-mono text-white px-1">{currentPage} / {totalPages}</span>
                  <button
                    disabled={currentPage === totalPages}
                    onClick={() => setCurrentPage((p) => Math.min(p + 1, totalPages))}
                    className="p-1.5 rounded bg-slate-800 text-slate-300 hover:text-white disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                    aria-label="Next page"
                  >
                    <ChevronRight className="w-4 h-4" aria-hidden="true" />
                  </button>
                </div>
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
