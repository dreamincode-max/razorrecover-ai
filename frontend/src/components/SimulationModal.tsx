"use client";

import { useState, useId } from "react";
import { runSimulation, SimulationResponse } from "@/lib/api";
import { X, CheckCircle2, AlertCircle, Loader2, Sparkles, Play } from "lucide-react";

interface SimulationModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess?: (res: SimulationResponse) => void;
}

export function SimulationModal({ isOpen, onClose, onSuccess }: SimulationModalProps) {
  const titleId = useId();
  const [caseCount, setCaseCount] = useState<number>(1000);
  const [seed, setSeed] = useState<number>(42);
  const [loading, setLoading] = useState<boolean>(false);
  const [result, setResult] = useState<SimulationResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [validationError, setValidationError] = useState<string | null>(null);

  if (!isOpen) return null;

  const validate = (): boolean => {
    if (!Number.isFinite(caseCount) || caseCount < 1 || caseCount > 10000) {
      setValidationError("Case count must be between 1 and 10,000.");
      return false;
    }
    setValidationError(null);
    return true;
  };

  const handleRunSimulation = async () => {
    if (!validate()) return;
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const res = await runSimulation({ case_count: caseCount, random_seed: seed });
      setResult(res);
      if (onSuccess) onSuccess(res);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Failed to execute batch simulation.";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Escape") onClose();
  };

  return (
    <div
      className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby={titleId}
      onKeyDown={handleKeyDown}
    >
      <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-xl shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="p-5 border-b border-slate-800 flex items-center justify-between bg-slate-950/60">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-blue-500/10 text-blue-400 border border-blue-500/20" aria-hidden="true">
              <Sparkles className="w-5 h-5" />
            </div>
            <div>
              <h2 id={titleId} className="text-base font-bold text-white tracking-tight">
                Batch Recovery Simulation
              </h2>
              <p className="text-xs text-slate-400">
                Simulate synthetic failure cases with a deterministic seed
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 transition-colors"
            aria-label="Close simulation modal"
          >
            <X className="w-5 h-5" aria-hidden="true" />
          </button>
        </div>

        {/* Body */}
        <div className="p-6 space-y-5">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label htmlFor="sim-case-count" className="block text-xs font-medium text-slate-400 mb-1.5">
                Number of Cases
                <span className="text-slate-500 ml-1">(1–10,000)</span>
              </label>
              <input
                id="sim-case-count"
                type="number"
                min="1"
                max="10000"
                step="100"
                value={caseCount}
                onChange={(e) => {
                  setCaseCount(Number(e.target.value));
                  setValidationError(null);
                }}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500 focus-visible:ring-2 focus-visible:ring-blue-500/40"
                aria-invalid={validationError ? "true" : undefined}
              />
            </div>
            <div>
              <label htmlFor="sim-seed" className="block text-xs font-medium text-slate-400 mb-1.5">
                Random Seed
                <span className="text-slate-500 ml-1">(reproducible)</span>
              </label>
              <input
                id="sim-seed"
                type="number"
                value={seed}
                onChange={(e) => setSeed(Number(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500 focus-visible:ring-2 focus-visible:ring-blue-500/40"
              />
            </div>
          </div>

          {validationError && (
            <div
              className="p-3.5 rounded-lg bg-amber-500/10 border border-amber-500/20 flex items-center gap-3 text-xs text-amber-400"
              role="alert"
            >
              <AlertCircle className="w-4 h-4 shrink-0" aria-hidden="true" />
              <span>{validationError}</span>
            </div>
          )}

          {error && (
            <div
              className="p-3.5 rounded-lg bg-rose-500/10 border border-rose-500/20 flex items-center gap-3 text-xs text-rose-400"
              role="alert"
            >
              <AlertCircle className="w-4 h-4 shrink-0" aria-hidden="true" />
              <span>{error}</span>
            </div>
          )}

          {result && (
            <div className="p-4 rounded-xl bg-slate-950/80 border border-blue-500/30 space-y-3">
              <div className="flex items-center justify-between border-b border-slate-800 pb-2">
                <span className="text-xs font-bold text-emerald-400 uppercase tracking-wider flex items-center gap-1.5">
                  <CheckCircle2 className="w-4 h-4" aria-hidden="true" />
                  {result.simulation_tag} — Completed
                </span>
                <span className="text-xs text-slate-400 font-mono">Seed #{seed}</span>
              </div>

              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="bg-slate-900 p-2.5 rounded-lg border border-slate-800">
                  <span className="text-slate-400 block text-[10px] uppercase font-bold">Revenue At Risk</span>
                  <span className="font-bold text-white text-sm">₹{Number(result.revenue_at_risk).toLocaleString()}</span>
                </div>
                <div className="bg-slate-900 p-2.5 rounded-lg border border-slate-800">
                  <span className="text-slate-400 block text-[10px] uppercase font-bold">Recovered Revenue</span>
                  <span className="font-bold text-emerald-400 text-sm">₹{Number(result.recovered_revenue).toLocaleString()}</span>
                </div>
                <div className="bg-slate-900 p-2.5 rounded-lg border border-slate-800">
                  <span className="text-slate-400 block text-[10px] uppercase font-bold">Recovery Rate</span>
                  <span className="font-bold text-blue-400 text-sm">{(result.recovery_rate * 100).toFixed(1)}%</span>
                </div>
                <div className="bg-slate-900 p-2.5 rounded-lg border border-slate-800">
                  <span className="text-slate-400 block text-[10px] uppercase font-bold">Policy Blocks</span>
                  <span className="font-bold text-amber-400 text-sm">{result.policy_blocks} cases</span>
                </div>
              </div>

              <p className="text-xs text-slate-300 bg-slate-900/60 p-2.5 rounded-lg border border-slate-800">
                {result.summary_message}
              </p>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-slate-800 bg-slate-950/60 flex items-center justify-end gap-3">
          <button
            onClick={onClose}
            className="px-4 py-2 text-xs font-medium text-slate-400 hover:text-white transition-colors rounded-lg hover:bg-slate-800"
          >
            Close
          </button>
          <button
            onClick={handleRunSimulation}
            disabled={loading}
            aria-busy={loading}
            aria-label={loading ? "Running simulation…" : "Execute batch simulation"}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white text-xs font-semibold shadow-md disabled:opacity-50 transition-all"
          >
            {loading ? (
              <Loader2 className="w-4 h-4 animate-spin" aria-hidden="true" />
            ) : (
              <Play className="w-3.5 h-3.5 fill-current" aria-hidden="true" />
            )}
            <span>{loading ? "Running…" : "Execute Simulation"}</span>
          </button>
        </div>
      </div>
    </div>
  );
}
