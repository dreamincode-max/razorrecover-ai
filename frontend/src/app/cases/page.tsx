"use client";

import { useState, useEffect, useCallback, useMemo } from "react";
import { Sidebar } from "@/components/Sidebar";
import { Header } from "@/components/Header";
import { fetchCases, RevenueCase } from "@/lib/api";
import Link from "next/link";
import {
  Briefcase,
  ArrowUpRight,
  Search,
  ChevronLeft,
  ChevronRight,
  Inbox,
  AlertTriangle,
  X
} from "lucide-react";

const STATUS_OPTIONS = ["ALL", "OPEN", "RECOVERED", "ESCALATED", "ACTION_REQUIRED"];

function StatusBadge({ status }: { status: string }) {
  const cls =
    status === "RECOVERED"
      ? "bg-emerald-500/15 text-emerald-400 border-emerald-500/30"
      : status === "ESCALATED"
      ? "bg-rose-500/15 text-rose-400 border-rose-500/30"
      : status === "ACTION_REQUIRED"
      ? "bg-amber-500/15 text-amber-400 border-amber-500/30"
      : "bg-slate-500/15 text-slate-400 border-slate-500/30";
  return (
    <span className={`px-2.5 py-0.5 rounded text-[10px] font-bold border ${cls}`}>
      {status.replace(/_/g, " ")}
    </span>
  );
}

export default function CasesPage() {
  const [cases, setCases] = useState<RevenueCase[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [searchQuery, setSearchQuery] = useState("");
  const [currentPage, setCurrentPage] = useState(1);
  const pageSize = 10;

  const loadCases = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchCases(statusFilter === "ALL" ? undefined : statusFilter, 100);
      setCases(data.items || []);
    } catch {
      setCases([
        { id: "case_01", payment_id: "pay_N89x201a", customer_id: "cust_C001", amount_at_risk: 24999.0, risk_type: "RECURRING_PAYMENT_FAILURE", risk_score: 85, priority: "HIGH", status: "ACTION_REQUIRED" },
        { id: "case_02", payment_id: "pay_N89x202b", customer_id: "cust_C002", amount_at_risk: 14999.0, risk_type: "HIGH_TICKET_TIMEOUT", risk_score: 92, priority: "URGENT", status: "RECOVERED" },
        { id: "case_03", payment_id: "pay_N89x203c", customer_id: "cust_C003", amount_at_risk: 49999.0, risk_type: "REPEAT_CARD_DECLINE", risk_score: 95, priority: "URGENT", status: "ESCALATED" },
        { id: "case_04", payment_id: "pay_N89x204d", customer_id: "cust_C004", amount_at_risk: 9999.0, risk_type: "AUTH_FAILURE", risk_score: 68, priority: "MEDIUM", status: "OPEN" },
        { id: "case_05", payment_id: "pay_N89x205e", customer_id: "cust_C005", amount_at_risk: 19999.0, risk_type: "INSUFFICIENT_FUNDS", risk_score: 74, priority: "MEDIUM", status: "RECOVERED" },
      ]);
    } finally {
      setLoading(false);
    }
  }, [statusFilter]);

  useEffect(() => {
    loadCases();
  }, [loadCases]);

  const filteredCases = useMemo(() => {
    const q = searchQuery.toLowerCase();
    return cases.filter((c) =>
      c.payment_id.toLowerCase().includes(q) ||
      c.customer_id.toLowerCase().includes(q) ||
      c.risk_type.toLowerCase().includes(q)
    );
  }, [cases, searchQuery]);

  const totalPages = Math.ceil(filteredCases.length / pageSize) || 1;
  const paginatedCases = useMemo(() => {
    const start = (currentPage - 1) * pageSize;
    return filteredCases.slice(start, start + pageSize);
  }, [filteredCases, currentPage]);

  const clearSearch = () => {
    setSearchQuery("");
    setCurrentPage(1);
  };

  return (
    <div className="flex min-h-screen bg-[#0b0f19]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Header onRefresh={loadCases} />

        <main className="flex-1 p-4 md:p-8 space-y-6 overflow-y-auto">
          {/* Page Header */}
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div>
              <h1 className="text-xl md:text-2xl font-bold text-white tracking-tight flex items-center gap-2">
                <Briefcase className="w-6 h-6 text-blue-400" aria-hidden="true" />
                <span>Agent Recovery Cases</span>
              </h1>
              <p className="text-xs text-slate-400 mt-1">
                Detected payment failure cases queued for autonomous recovery
              </p>
            </div>

            {/* Filter Controls */}
            <div className="flex flex-wrap items-center gap-3">
              {/* Search */}
              <div className="relative">
                <Search
                  className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2"
                  aria-hidden="true"
                />
                <input
                  type="search"
                  placeholder="Search payment, customer, risk type…"
                  value={searchQuery}
                  onChange={(e) => {
                    setSearchQuery(e.target.value);
                    setCurrentPage(1);
                  }}
                  aria-label="Search cases"
                  className="bg-slate-900 border border-slate-800 rounded-lg pl-8 pr-8 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 focus-visible:ring-2 focus-visible:ring-blue-500/40 w-56"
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

              {/* Status Tabs */}
              <div
                className="flex items-center gap-1 bg-slate-900 p-1 rounded-lg border border-slate-800 text-xs"
                role="tablist"
                aria-label="Filter cases by status"
              >
                {STATUS_OPTIONS.map((s) => (
                  <button
                    key={s}
                    role="tab"
                    aria-selected={statusFilter === s}
                    onClick={() => {
                      setStatusFilter(s);
                      setCurrentPage(1);
                    }}
                    className={`px-3 py-1 rounded-md font-medium transition-all ${
                      statusFilter === s
                        ? "bg-blue-600 text-white shadow-sm"
                        : "text-slate-400 hover:text-white"
                    }`}
                  >
                    {s.replace(/_/g, " ")}
                  </button>
                ))}
              </div>
            </div>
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

          {/* Table Container */}
          <div className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4">
            <div className="overflow-x-auto">
              <table
                className="w-full text-left text-xs text-slate-300"
                aria-label="Agent recovery cases"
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
                    Array.from({ length: 5 }).map((_, idx) => (
                      <tr key={idx} className="animate-pulse">
                        <td className="py-3.5 px-4"><div className="h-3 w-24 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-20 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-16 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-32 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-12 skeleton rounded" /></td>
                        <td className="py-3.5 px-4"><div className="h-3 w-20 skeleton rounded" /></td>
                        <td className="py-3.5 px-4 text-right"><div className="h-3 w-14 skeleton rounded ml-auto" /></td>
                      </tr>
                    ))
                  ) : paginatedCases.length === 0 ? (
                    <tr>
                      <td colSpan={7} className="py-12 text-center">
                        <div className="flex flex-col items-center justify-center space-y-2">
                          <div className="p-3 rounded-full bg-slate-800/60 text-slate-500">
                            <Inbox className="w-6 h-6" aria-hidden="true" />
                          </div>
                          <span className="text-sm font-semibold text-slate-300">No matching cases</span>
                          <p className="text-xs text-slate-500 max-w-xs">
                            {searchQuery
                              ? `No cases match "${searchQuery}". Try clearing the search.`
                              : "No cases found for the selected status filter."}
                          </p>
                          {searchQuery && (
                            <button
                              onClick={clearSearch}
                              className="mt-1 text-xs text-blue-400 hover:text-blue-300 underline underline-offset-2"
                            >
                              Clear search
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ) : (
                    paginatedCases.map((c, idx) => (
                      <tr
                        key={c.id || c.payment_id || idx}
                        className="hover:bg-slate-800/40 transition-colors"
                      >
                        <td className="py-3.5 px-4 font-mono font-medium text-white">{c.payment_id}</td>
                        <td className="py-3.5 px-4 font-mono text-slate-400">{c.customer_id}</td>
                        <td className="py-3.5 px-4 font-bold text-white">
                          ₹{Number(c.amount_at_risk).toLocaleString()}
                        </td>
                        <td className="py-3.5 px-4 font-medium text-slate-300">{c.risk_type}</td>
                        <td className="py-3.5 px-4 font-bold text-rose-400">{c.risk_score}/100</td>
                        <td className="py-3.5 px-4">
                          <StatusBadge status={c.status} />
                        </td>
                        <td className="py-3.5 px-4 text-right">
                          <Link
                            href={`/cases/${c.id || c.payment_id}`}
                            className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-blue-400 hover:text-blue-300 font-medium text-[11px] inline-flex items-center gap-1"
                            aria-label={`Inspect case ${c.payment_id}`}
                          >
                            <span>Inspect</span>
                            <ArrowUpRight className="w-3 h-3" aria-hidden="true" />
                          </Link>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            {!loading && filteredCases.length > 0 && (
              <div className="flex items-center justify-between border-t border-slate-800/80 pt-4 text-xs text-slate-400">
                <span>
                  Showing{" "}
                  <span className="text-white font-medium">
                    {(currentPage - 1) * pageSize + 1}–
                    {Math.min(currentPage * pageSize, filteredCases.length)}
                  </span>{" "}
                  of <span className="text-white font-medium">{filteredCases.length}</span> cases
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
                  <span className="font-mono text-white px-1">
                    {currentPage} / {totalPages}
                  </span>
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
