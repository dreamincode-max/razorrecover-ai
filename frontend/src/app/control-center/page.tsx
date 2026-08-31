"use client";

import { useState } from "react";
import { Sidebar } from "@/components/Sidebar";
import { Header } from "@/components/Header";
import { runOrchestrationWorkflow, OrchestrationRunResponse } from "@/lib/api";
import {
  PlayCircle,
  CheckCircle2,
  AlertTriangle,
  Loader2,
  Sparkles,
} from "lucide-react";

const STEPS = [
  { label: "DETECTING", desc: "Identify revenue risk and high-ticket failures" },
  { label: "DIAGNOSING", desc: "LLM root-cause classification with confidence scoring" },
  { label: "PREDICTING", desc: "ML recovery probability score per intervention" },
  { label: "PLANNING", desc: "Strategy agent expected-value action selection" },
  { label: "POLICY_CHECK", desc: "Deterministic financial policy guardrail validation" },
  { label: "EXECUTING", desc: "Recovery action dispatched via payment gateway API" },
  { label: "VERIFYING", desc: "Post-action settlement state confirmed" },
  { label: "COMPLETED", desc: "Workflow completed and outcome logged" },
];

interface FieldError {
  paymentId?: string;
  amount?: string;
}

export default function ControlCenterPage() {
  const [loading, setLoading] = useState(false);
  const [workflowState, setWorkflowState] = useState<string>("IDLE");
  const [result, setResult] = useState<OrchestrationRunResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [paymentId, setPaymentId] = useState("pay_live_887766");
  const [customerId, setCustomerId] = useState("cust_enterprise_102");
  const [amount, setAmount] = useState<number | "">(24999);
  const [scenario, setScenario] = useState<string>("success");
  const [fieldErrors, setFieldErrors] = useState<FieldError>({});

  const validate = (): boolean => {
    const errs: FieldError = {};
    if (!paymentId.trim()) errs.paymentId = "Payment ID is required.";
    if (amount === "" || Number(amount) <= 0) errs.amount = "Amount must be greater than 0.";
    setFieldErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const runWorkflow = async () => {
    if (!validate()) return;
    setLoading(true);
    setError(null);
    setResult(null);

    for (let i = 0; i < STEPS.length - 1; i++) {
      setWorkflowState(STEPS[i].label);
      await new Promise((r) => setTimeout(r, 150));
    }

    try {
      const res = await runOrchestrationWorkflow({
        payment_id: paymentId,
        customer_id: customerId,
        amount: Number(amount),
        simulate_scenario: scenario,
      });
      setResult(res);
      setWorkflowState("COMPLETED");
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Workflow execution failed.";
      setError(msg);
      setWorkflowState("FAILED");
    } finally {
      setLoading(false);
    }
  };

  const currentStepIdx = STEPS.findIndex((s) => s.label === workflowState);

  return (
    <div className="flex min-h-screen bg-[#0b0f19]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Header />

        <main className="flex-1 p-4 md:p-8 space-y-6 md:space-y-8 overflow-y-auto">
          {/* Page Header */}
          <div className="flex items-center justify-between gap-4">
            <div>
              <h1 className="text-xl md:text-2xl font-bold text-white tracking-tight flex items-center gap-2">
                <PlayCircle className="w-6 h-6 text-blue-400" aria-hidden="true" />
                <span>Live Agent Control Center</span>
              </h1>
              <p className="text-xs text-slate-400 mt-1">
                Execute autonomous recovery workflows with live backend state transitions
              </p>
            </div>

            <button
              onClick={runWorkflow}
              disabled={loading}
              aria-busy={loading}
              aria-label={loading ? "Running recovery agent…" : "Run recovery agent"}
              className="flex items-center gap-2.5 px-5 py-2.5 rounded-xl bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 text-white font-bold text-sm shadow-xl shadow-blue-500/25 disabled:opacity-50 transition-all active:scale-95"
            >
              {loading ? (
                <Loader2 className="w-4 h-4 animate-spin" aria-hidden="true" />
              ) : (
                <Sparkles className="w-4 h-4 fill-current text-amber-300" aria-hidden="true" />
              )}
              <span>{loading ? "Running…" : "Run Recovery Agent"}</span>
            </button>
          </div>

          {/* Error Banner */}
          {error && (
            <div
              className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-3"
              role="alert"
            >
              <AlertTriangle className="w-5 h-5 shrink-0" aria-hidden="true" />
              <span>{error}</span>
            </div>
          )}

          {/* Config + Stepper */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 md:gap-8">
            {/* Input Config */}
            <div className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4">
              <h2 className="text-sm font-bold text-white tracking-tight border-b border-slate-800 pb-3">
                Recovery Case Parameters
              </h2>

              <div className="space-y-4 text-xs">
                {/* Payment ID */}
                <div>
                  <label htmlFor="cc-payment-id" className="block text-slate-400 font-medium mb-1">
                    Payment ID <span className="text-rose-400">*</span>
                  </label>
                  <input
                    id="cc-payment-id"
                    type="text"
                    value={paymentId}
                    onChange={(e) => {
                      setPaymentId(e.target.value);
                      if (fieldErrors.paymentId) setFieldErrors((p) => ({ ...p, paymentId: undefined }));
                    }}
                    aria-invalid={fieldErrors.paymentId ? "true" : undefined}
                    aria-describedby={fieldErrors.paymentId ? "cc-payment-id-err" : undefined}
                    className={`w-full bg-slate-950 border rounded-lg px-3 py-2 text-white font-mono focus:outline-none focus:border-blue-500 ${
                      fieldErrors.paymentId ? "border-rose-500" : "border-slate-800"
                    }`}
                  />
                  {fieldErrors.paymentId && (
                    <p id="cc-payment-id-err" className="mt-1 text-[11px] text-rose-400" role="alert">
                      {fieldErrors.paymentId}
                    </p>
                  )}
                </div>

                {/* Customer ID */}
                <div>
                  <label htmlFor="cc-customer-id" className="block text-slate-400 font-medium mb-1">
                    Customer ID
                  </label>
                  <input
                    id="cc-customer-id"
                    type="text"
                    value={customerId}
                    onChange={(e) => setCustomerId(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white font-mono focus:outline-none focus:border-blue-500"
                  />
                </div>

                {/* Amount */}
                <div>
                  <label htmlFor="cc-amount" className="block text-slate-400 font-medium mb-1">
                    Amount at Risk (₹) <span className="text-rose-400">*</span>
                  </label>
                  <input
                    id="cc-amount"
                    type="number"
                    min="1"
                    value={amount}
                    onChange={(e) => {
                      setAmount(e.target.value === "" ? "" : Number(e.target.value));
                      if (fieldErrors.amount) setFieldErrors((p) => ({ ...p, amount: undefined }));
                    }}
                    aria-invalid={fieldErrors.amount ? "true" : undefined}
                    aria-describedby={fieldErrors.amount ? "cc-amount-err" : undefined}
                    className={`w-full bg-slate-950 border rounded-lg px-3 py-2 text-white focus:outline-none focus:border-blue-500 ${
                      fieldErrors.amount ? "border-rose-500" : "border-slate-800"
                    }`}
                  />
                  {fieldErrors.amount && (
                    <p id="cc-amount-err" className="mt-1 text-[11px] text-rose-400" role="alert">
                      {fieldErrors.amount}
                    </p>
                  )}
                </div>

                {/* Scenario */}
                <div>
                  <label htmlFor="cc-scenario" className="block text-slate-400 font-medium mb-1">
                    Simulate Scenario
                  </label>
                  <select
                    id="cc-scenario"
                    value={scenario}
                    onChange={(e) => setScenario(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-blue-500"
                  >
                    <option value="success">Normal Success Path</option>
                    <option value="policy_blocked">Policy Blocked (Opt-Out / Retry Cap)</option>
                    <option value="api_timeout">Gateway API Timeout</option>
                    <option value="already_succeeded">Payment Already Succeeded</option>
                  </select>
                </div>
              </div>
            </div>

            {/* Stepper */}
            <div className="lg:col-span-2 p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <h2 className="text-sm font-bold text-white tracking-tight">Autonomous Workflow Stepper</h2>
                <span className="font-mono text-xs text-blue-400 font-bold bg-blue-500/10 px-2.5 py-0.5 rounded border border-blue-500/20">
                  {workflowState}
                </span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {STEPS.map((item, idx) => {
                  const isCurrent = workflowState === item.label;
                  const isPast = currentStepIdx > idx || workflowState === "COMPLETED";

                  return (
                    <div
                      key={item.label}
                      className={`p-3.5 rounded-xl border transition-all ${
                        isCurrent
                          ? "bg-blue-500/15 border-blue-500 text-white shadow-md shadow-blue-500/10"
                          : isPast
                          ? "bg-emerald-500/10 border-emerald-500/40 text-emerald-300"
                          : "bg-slate-950/60 border-slate-800 text-slate-400"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold font-mono tracking-tight">
                          {idx + 1}. {item.label}
                        </span>
                        {isPast ? (
                          <CheckCircle2 className="w-4 h-4 text-emerald-400" aria-hidden="true" />
                        ) : isCurrent ? (
                          <Loader2 className="w-4 h-4 text-blue-400 animate-spin" aria-hidden="true" />
                        ) : null}
                      </div>
                      <p className="text-[11px] mt-1 opacity-80">{item.desc}</p>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Workflow Outcome */}
          {result && (
            <div className="p-6 rounded-xl bg-slate-900/90 border border-blue-500/40 space-y-6">
              <div className="flex items-center justify-between border-b border-slate-800 pb-4">
                <div>
                  <h2 className="text-base font-bold text-white tracking-tight flex items-center gap-2">
                    <CheckCircle2 className="w-5 h-5 text-emerald-400" aria-hidden="true" />
                    <span>Workflow Result</span>
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Response from <code className="font-mono text-slate-300">/agent/run</code>
                  </p>
                </div>
                <span className="px-3 py-1 rounded-lg text-xs font-bold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
                  {result.final_status}
                </span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3 text-xs">
                <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
                  <span className="text-slate-400 text-[10px] uppercase font-bold">Final Status</span>
                  <p className="font-bold text-white mt-1 font-mono">{result.final_status}</p>
                </div>
                <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
                  <span className="text-slate-400 text-[10px] uppercase font-bold">Action Taken</span>
                  <p className="font-bold text-blue-400 mt-1 font-mono">{result.selected_action}</p>
                </div>
                <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
                  <span className="text-slate-400 text-[10px] uppercase font-bold">Policy Decision</span>
                  <p className={`font-bold mt-1 ${result.policy_result?.decision === "ALLOW" ? "text-emerald-400" : "text-rose-400"}`}>
                    {result.policy_result?.decision || "—"}
                  </p>
                </div>
                <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
                  <span className="text-slate-400 text-[10px] uppercase font-bold">Amount Recovered</span>
                  <p className="font-bold text-emerald-400 mt-1">
                    ₹{Number(result.outcome?.amount_recovered || 0).toLocaleString()}
                  </p>
                </div>
                <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
                  <span className="text-slate-400 text-[10px] uppercase font-bold">Recovery Status</span>
                  <p className="font-bold text-white mt-1">{result.outcome?.recovery_status || "—"}</p>
                </div>
              </div>

              {result.policy_result?.reason && (
                <p className="text-xs text-slate-400 bg-slate-950/60 p-3 rounded-lg border border-slate-800">
                  <span className="font-semibold text-slate-300">Policy note: </span>
                  {result.policy_result.reason}
                </p>
              )}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
