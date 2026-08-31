"use client";

import { useState, useEffect, useCallback } from "react";
import { fetchHealth } from "@/lib/api";
import { RefreshCw, Play, ShieldAlert, CheckCircle2, Search } from "lucide-react";

interface HeaderProps {
  onRefresh?: () => void;
  onOpenSimulation?: () => void;
}

export function Header({ onRefresh, onOpenSimulation }: HeaderProps) {
  const [backendHealthy, setBackendHealthy] = useState<boolean | null>(null);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const checkHealth = useCallback(async () => {
    try {
      const res = await fetchHealth();
      setBackendHealthy(res.status === "ok");
    } catch {
      setBackendHealthy(false);
    }
  }, []);

  useEffect(() => {
    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, [checkHealth]);

  const handleRefreshClick = () => {
    setIsRefreshing(true);
    checkHealth();
    if (onRefresh) onRefresh();
    setTimeout(() => setIsRefreshing(false), 600);
  };

  return (
    <header
      className="h-16 bg-[#0f172a]/90 backdrop-blur-md border-b border-slate-800 px-4 md:px-6 flex items-center justify-between sticky top-0 z-20"
      role="banner"
    >
      {/* Global Search */}
      <div className="relative w-64 md:w-80">
        <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" aria-hidden="true" />
        <input
          type="search"
          placeholder="Search payment ID, customer, case..."
          aria-label="Global search"
          className="w-full bg-slate-900/90 border border-slate-700/80 rounded-lg pl-9 pr-4 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-blue-500 focus-visible:ring-2 focus-visible:ring-blue-500/40 transition-colors"
        />
      </div>

      {/* Action Controls & Health */}
      <div className="flex items-center gap-3 md:gap-4">
        {/* Backend API Health Status */}
        <div
          className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-xs"
          aria-live="polite"
          aria-label="Backend connection status"
        >
          {backendHealthy === true ? (
            <>
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" aria-hidden="true" />
              <span className="text-slate-300 font-medium">
                API: <span className="text-emerald-400">Connected</span>
              </span>
            </>
          ) : backendHealthy === false ? (
            <>
              <ShieldAlert className="w-3.5 h-3.5 text-amber-400" aria-hidden="true" />
              <span className="text-slate-300 font-medium">
                API: <span className="text-amber-400">Offline (Demo Data)</span>
              </span>
            </>
          ) : (
            <span className="text-slate-400 font-medium animate-pulse">Checking API...</span>
          )}
        </div>

        {/* Refresh Data */}
        <button
          onClick={handleRefreshClick}
          className="p-2 text-slate-400 hover:text-white bg-slate-900 border border-slate-800 rounded-lg hover:border-slate-700 transition-all"
          aria-label="Refresh dashboard data"
          title="Refresh Data"
        >
          <RefreshCw
            className={`w-4 h-4 ${isRefreshing ? "animate-spin text-blue-400" : ""}`}
            aria-hidden="true"
          />
        </button>

        {/* Run Batch Simulation Button */}
        {onOpenSimulation && (
          <button
            onClick={onOpenSimulation}
            className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white text-xs font-semibold shadow-md shadow-blue-500/20 transition-all"
            aria-label="Open batch simulation"
          >
            <Play className="w-3.5 h-3.5 fill-current" aria-hidden="true" />
            <span className="hidden sm:inline">Run Simulation</span>
          </button>
        )}
      </div>
    </header>
  );
}
