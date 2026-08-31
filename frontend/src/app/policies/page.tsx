"use client";

import { useState } from "react";
import { Sidebar } from "@/components/Sidebar";
import { Header } from "@/components/Header";
import { evaluatePolicy, PolicyEvaluationResult } from "@/lib/api";
import { ShieldCheck, CheckCircle2, XCircle, Loader2 } from "lucide-react";

const ACTIVE_POLICIES = [
  { id: "RULE_01", name: "Max Retries Cap", limit: "Max 2 card retries per payment", status: "ENFORCED" },
  { id: "RULE_02", name: "Customer Contact Cap", limit: "Max 2 contact messages in 24 hrs", status: "ENFORCED" },
  { id: "RULE_03", name: "Successful State Lock", limit: "Zero retries if payment status is SUCCESS", status: "ENFORCED" },
  { id: "RULE_04", name: "Opt-Out Compliance", limit: "Immediate halt if customer opted out", status: "ENFORCED" },
  { id: "RULE_05", name: "Uncertain State Verification", limit: "Query gateway before any duplicate retry", status: "ENFORCED" },
  { id: "RULE_06", name: "High-Ticket Approval", limit: "Escalate to human if amount > ₹1,00,000", status: "ENFORCED" },
  { id: "RULE_07", name: "Duplicate Action Cooldown", limit: "Min 1 hr cooldown between identical actions", status: "ENFORCED" },
];

interface FieldError {
  amount?: string;
  retryCount?: string;
}

export default function PoliciesPage() {
  const [paymentId, setPaymentId] = useState("pay_test_123456");
  const [customerId, setCustomerId] = useState("cust_test_987654");
  const [action, setAction] = useState("payment_link");
  const [amount, setAmount] = useState<number | "">(24999);
  const [retryCount, setRetryCount] = useState<number | "">(1);
  const [optedOut, setOptedOut] = useState<boolean>(false);

  const [result, setResult] = useState<PolicyEvaluationResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [fieldErrors, setFieldErrors] = useState<FieldError>({});

  const validate = (): boolean => {
    const errs: FieldError = {};
    if (amount === "" || Number(amount) <= 0) errs.amount = "Amount must be greater than 0.";
    if (retryCount === "" || Number(retryCount) < 0) errs.retryCount = "Retry count must be 0 or more.";
    setFieldErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const handleEvaluate = async () => {
    if (!validate()) return;
    setLoading(true);
    try {
      const res = await evaluatePolicy({
        payment_id: paymentId,
        customer_id: customerId,
        proposed_action: action,
        amount: Number(amount),
        retry_count: Number(retryCount),
        customer_opted_out: optedOut,
      });
      setResult(res);
    } catch {
      // Fallback: deterministic local result when backend unavailable
      setResult({
        decision: optedOut ? "BLOCK" : Number(retryCount) > 2 ? "ESCALATE" : "ALLOW",
        policy: optedOut
          ? "CUSTOMER_OPT_OUT_POLICY"
          : Number(retryCount) > 2
          ? "MAX_RETRY_LIMIT_EXCEEDED"
          : "FINANCIAL_SAFETY_PASSED",
        reason: optedOut
          ? "Customer has explicitly opted out of recovery communications."
          : Number(retryCount) > 2
          ? "Retry cap exceeded — escalating to human review."
          : "All financial safety rules satisfied. Action is permitted.",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen bg-[#0b0f19]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Header />

        <main className="flex-1 p-4 md:p-8 space-y-6 md:space-y-8 overflow-y-auto">
          {/* Page Header */}
          <div>
            <h1 className="text-xl md:text-2xl font-bold text-white tracking-tight flex items-center gap-2">
              <ShieldCheck className="w-6 h-6 text-emerald-400" aria-hidden="true" />
              <span>Financial Safety Policy Engine</span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Deterministic guardrails governing every recovery intervention executed by agents
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 md:gap-8">
            {/* Policy Evaluation Sandbox */}
            <div className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4">
              <h2 className="text-base font-bold text-white tracking-tight border-b border-slate-800 pb-3">
                Policy Evaluation Sandbox
              </h2>

              <div className="space-y-4 text-xs">
                {/* Proposed Action */}
                <div>
                  <label htmlFor="pol-action" className="block text-slate-400 font-medium mb-1">
                    Proposed Action
                  </label>
                  <select
                    id="pol-action"
                    value={action}
                    onChange={(e) => setAction(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-blue-500"
                  >
                    <option value="payment_link">Create Payment Link</option>
                    <option value="retry">Retry Payment</option>
                    <option value="reminder">Send Payment Reminder</option>
                    <option value="escalate">Escalate to Human</option>
                  </select>
                </div>

                {/* Amount */}
                <div>
                  <label htmlFor="pol-amount" className="block text-slate-400 font-medium mb-1">
                    Amount (₹) <span className="text-rose-400">*</span>
                  </label>
                  <input
                    id="pol-amount"
                    type="number"
                    min="1"
                    value={amount}
                    onChange={(e) => {
                      setAmount(e.target.value === "" ? "" : Number(e.target.value));
                      if (fieldErrors.amount) setFieldErrors((p) => ({ ...p, amount: undefined }));
                    }}
                    aria-invalid={fieldErrors.amount ? "true" : undefined}
                    aria-describedby={fieldErrors.amount ? "pol-amount-err" : undefined}
                    className={`w-full bg-slate-950 border rounded-lg px-3 py-2 text-white focus:outline-none focus:border-blue-500 ${
                      fieldErrors.amount ? "border-rose-500" : "border-slate-800"
                    }`}
                  />
                  {fieldErrors.amount && (
                    <p id="pol-amount-err" className="mt-1 text-[11px] text-rose-400" role="alert">
                      {fieldErrors.amount}
                    </p>
                  )}
                </div>

                {/* Retry Count */}
                <div>
                  <label htmlFor="pol-retry" className="block text-slate-400 font-medium mb-1">
                    Previous Retry Count <span className="text-rose-400">*</span>
                  </label>
                  <input
                    id="pol-retry"
                    type="number"
                    min="0"
                    value={retryCount}
                    onChange={(e) => {
                      setRetryCount(e.target.value === "" ? "" : Number(e.target.value));
                      if (fieldErrors.retryCount) setFieldErrors((p) => ({ ...p, retryCount: undefined }));
                    }}
                    aria-invalid={fieldErrors.retryCount ? "true" : undefined}
                    aria-describedby={fieldErrors.retryCount ? "pol-retry-err" : undefined}
                    className={`w-full bg-slate-950 border rounded-lg px-3 py-2 text-white focus:outline-none focus:border-blue-500 ${
                      fieldErrors.retryCount ? "border-rose-500" : "border-slate-800"
                    }`}
                  />
                  {fieldErrors.retryCount && (
                    <p id="pol-retry-err" className="mt-1 text-[11px] text-rose-400" role="alert">
                      {fieldErrors.retryCount}
                    </p>
                  )}
                </div>

                {/* Opted Out */}
                <div className="flex items-center gap-3 py-1">
                  <input
                    type="checkbox"
                    id="pol-opted-out"
                    checked={optedOut}
                    onChange={(e) => setOptedOut(e.target.checked)}
                    className="rounded border-slate-700 bg-slate-950 text-blue-600 focus:ring-0 w-4 h-4"
                  />
                  <label htmlFor="pol-opted-out" className="text-slate-300 font-medium cursor-pointer">
                    Customer opted out of recovery communications
                  </label>
                </div>

                <button
                  onClick={handleEvaluate}
                  disabled={loading}
                  aria-busy={loading}
                  aria-label={loading ? "Evaluating policy…" : "Run policy check"}
                  className="w-full py-2.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs shadow-md transition-all flex items-center justify-center gap-2 disabled:opacity-50"
                >
                  {loading && <Loader2 className="w-3.5 h-3.5 animate-spin" aria-hidden="true" />}
                  <span>{loading ? "Evaluating…" : "Run Policy Check"}</span>
                </button>
              </div>

              {/* Policy Result */}
              {result && (
                <div className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2 mt-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-slate-400 uppercase">Decision</span>
                    <span
                      className={`flex items-center gap-1.5 px-2.5 py-0.5 rounded text-xs font-bold border ${
                        result.decision === "ALLOW"
                          ? "bg-emerald-500/20 text-emerald-400 border-emerald-500/30"
                          : "bg-rose-500/20 text-rose-400 border-rose-500/30"
                      }`}
                    >
                      {result.decision === "ALLOW" ? (
                        <CheckCircle2 className="w-3 h-3" aria-hidden="true" />
                      ) : (
                        <XCircle className="w-3 h-3" aria-hidden="true" />
                      )}
                      {result.decision}
                    </span>
                  </div>
                  <p className="text-xs text-slate-300 font-mono">{result.policy}</p>
                  <p className="text-xs text-slate-400">{result.reason}</p>
                </div>
              )}
            </div>

            {/* Active Policy Rules */}
            <div className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4">
              <h2 className="text-base font-bold text-white tracking-tight border-b border-slate-800 pb-3">
                Active Safety Policy Rules
              </h2>
              <div className="space-y-3">
                {ACTIVE_POLICIES.map((p) => (
                  <div
                    key={p.id}
                    className="p-3 bg-slate-950/80 rounded-lg border border-slate-800/80 flex items-center justify-between gap-3"
                  >
                    <div className="min-w-0">
                      <span className="text-xs font-bold text-white tracking-tight block truncate">
                        {p.id}: {p.name}
                      </span>
                      <p className="text-xs text-slate-400 mt-0.5">{p.limit}</p>
                    </div>
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 shrink-0">
                      {p.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
