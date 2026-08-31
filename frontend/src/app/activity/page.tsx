"use client";

import { useState } from "react";
import { Sidebar } from "@/components/Sidebar";
import { Header } from "@/components/Header";
import { Activity, ShieldCheck, Zap, Brain, Target, CheckCircle2, Play, AlertCircle } from "lucide-react";

export default function AgentActivityPage() {
  const [activities] = useState([
    {
      id: "act-1",
      agent: "Revenue Detection Agent",
      event: "CASE_DETECTED",
      details: "Identified payment failure ₹24,999.00 (Risk Score: 0.87). Classified as payment_failure.",
      timestamp: "10 seconds ago",
      status: "SUCCESS"
    },
    {
      id: "act-2",
      agent: "Revenue Diagnosis Agent",
      event: "ROOT_CAUSE_DIAGNOSED",
      details: "Diagnosed cause: temporary_bank_issue (Confidence: 89%). Recommended retry / link.",
      timestamp: "8 seconds ago",
      status: "SUCCESS"
    },
    {
      id: "act-3",
      agent: "ML Recovery Predictor",
      event: "PROBABILITY_PREDICTED",
      details: "Calculated recovery probability: retry=88%, payment_link=92%, reminder=60%.",
      timestamp: "6 seconds ago",
      status: "SUCCESS"
    },
    {
      id: "act-4",
      agent: "Recovery Strategy Agent",
      event: "STRATEGY_FORMULATED",
      details: "Formulated action: payment_link. Expected recovery: ₹22,999.08.",
      timestamp: "4 seconds ago",
      status: "SUCCESS"
    },
    {
      id: "act-5",
      agent: "Deterministic Policy Engine",
      event: "POLICY_GATE_EVALUATED",
      details: "Decision: ALLOW (Rule #1 Retry Limit Passed, Rule #2 Contact Cap Passed).",
      timestamp: "2 seconds ago",
      status: "ALLOWED"
    },
    {
      id: "act-6",
      agent: "Payment Verifier Service",
      event: "ACTION_VERIFIED",
      details: "Verified payment link created successfully via Razorpay provider.",
      timestamp: "Just now",
      status: "VERIFIED"
    }
  ]);

  return (
    <div className="flex min-h-screen bg-[#0b0f19]">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Header />

        <main className="flex-1 p-8 space-y-6 overflow-y-auto">
          {/* Header */}
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-white tracking-tight">Live Agent Activity Stream</h1>
              <p className="text-xs text-slate-400 mt-1">Real-time execution log of Detector, Diagnostician, ML Predictor, Strategist & Policy Engine</p>
            </div>
            <div className="flex items-center gap-2">
              <span className="relative flex h-2.5 w-2.5">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
              </span>
              <span className="text-xs font-semibold text-emerald-400 uppercase tracking-wider">Live Monitoring</span>
            </div>
          </div>

          {/* Activity Timeline Stream */}
          <div className="p-6 rounded-xl bg-slate-900/80 border border-slate-800 space-y-4">
            <div className="space-y-4">
              {activities.map((act) => (
                <div key={act.id} className="p-4 rounded-xl bg-slate-950/80 border border-slate-800/80 flex items-start gap-4 hover:border-slate-700 transition-all">
                  <div className="p-2.5 rounded-lg bg-blue-500/10 text-blue-400 border border-blue-500/20 shrink-0">
                    <Activity className="w-4 h-4" />
                  </div>

                  <div className="flex-1 space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-white tracking-tight">{act.agent}</span>
                      <span className="text-[10px] text-slate-500 font-mono">{act.timestamp}</span>
                    </div>
                    <div className="text-xs font-semibold text-blue-400 font-mono">{act.event}</div>
                    <p className="text-xs text-slate-300 bg-slate-900/60 p-2.5 rounded-lg border border-slate-800">
                      {act.details}
                    </p>
                  </div>

                  <span className="px-2.5 py-1 rounded-full text-[10px] font-bold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 shrink-0">
                    {act.status}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
