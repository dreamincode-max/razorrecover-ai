"use client";

import { Sidebar } from "@/components/Sidebar";
import { Header } from "@/components/Header";
import { Info } from "lucide-react";

export default function SettingsPage() {
  return (
    <div className="flex min-h-screen bg-[#0b0f19]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Header />

        <main className="flex-1 p-4 md:p-8 space-y-6 md:space-y-8 overflow-y-auto">
          <div>
            <h1 className="text-xl md:text-2xl font-bold text-white tracking-tight">System Settings</h1>
            <p className="text-xs text-slate-400 mt-1">
              Configuration for the RazorRecover AI platform
            </p>
          </div>

          {/* Info Note */}
          <div className="p-3.5 rounded-lg bg-blue-500/10 border border-blue-500/20 flex items-start gap-3 text-xs text-blue-300 max-w-2xl">
            <Info className="w-4 h-4 shrink-0 mt-0.5 text-blue-400" aria-hidden="true" />
            <p>
              These settings are managed via environment variables on the backend. The values
              shown below are read-only and reflect the current runtime configuration.
            </p>
          </div>

          <div className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-5 max-w-2xl">
            <div className="space-y-4 text-xs">
              {/* Payment Provider Mode */}
              <div>
                <label
                  htmlFor="setting-provider"
                  className="block text-slate-400 font-medium mb-1"
                >
                  Payment Provider Mode
                </label>
                <select
                  id="setting-provider"
                  defaultValue="mock"
                  disabled
                  aria-disabled="true"
                  className="w-full bg-slate-950/60 border border-slate-800 rounded-lg px-3 py-2 text-slate-500 cursor-not-allowed"
                >
                  <option value="mock">mock (MockPaymentProvider — Default)</option>
                  <option value="razorpay_test">razorpay_test (Razorpay Test Mode API)</option>
                </select>
                <p className="mt-1 text-[11px] text-slate-500">
                  Set via <code className="font-mono">PAYMENT_PROVIDER</code> environment variable.
                </p>
              </div>

              {/* Razorpay Key ID */}
              <div>
                <label
                  htmlFor="setting-rzp-key"
                  className="block text-slate-400 font-medium mb-1"
                >
                  Razorpay Key ID
                </label>
                <input
                  id="setting-rzp-key"
                  type="text"
                  readOnly
                  aria-readonly="true"
                  className="w-full bg-slate-950/60 border border-slate-800 rounded-lg px-3 py-2 text-slate-500 cursor-not-allowed font-mono"
                  value="Configured via RAZORPAY_KEY_ID env var"
                />
              </div>

              {/* AI Model */}
              <div>
                <label
                  htmlFor="setting-ai-model"
                  className="block text-slate-400 font-medium mb-1"
                >
                  AI Provider Model
                </label>
                <input
                  id="setting-ai-model"
                  type="text"
                  readOnly
                  aria-readonly="true"
                  className="w-full bg-slate-950/60 border border-slate-800 rounded-lg px-3 py-2 text-slate-500 cursor-not-allowed font-mono"
                  value="Configured via AI_MODEL env var"
                />
              </div>
            </div>

            <p className="text-[11px] text-slate-500 pt-2 border-t border-slate-800/60">
              To change configuration, update the <code className="font-mono">.env</code> file in
              the backend directory and restart the server.
            </p>
          </div>
        </main>
      </div>
    </div>
  );
}
