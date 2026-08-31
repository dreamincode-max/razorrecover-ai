"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { removeAuthToken } from "@/lib/api";
import {
  LayoutDashboard,
  PlayCircle,
  AlertTriangle,
  Briefcase,
  Activity,
  BarChart3,
  Award,
  ShieldCheck,
  FileText,
  Settings,
  Zap,
  LogOut,
  UserCheck
} from "lucide-react";

const NAV_ITEMS = [
  { label: "Dashboard", href: "/", icon: LayoutDashboard },
  { label: "Control Center", href: "/control-center", icon: PlayCircle, highlight: true },
  { label: "Evaluation Report", href: "/evaluation", icon: Award, highlight: true },
  { label: "Revenue Risk", href: "/risk", icon: AlertTriangle },
  { label: "Agent Cases", href: "/cases", icon: Briefcase },
  { label: "Agent Activity", href: "/activity", icon: Activity },
  { label: "Analytics", href: "/analytics", icon: BarChart3 },
  { label: "Policies", href: "/policies", icon: ShieldCheck },
  { label: "Audit Trail", href: "/audit", icon: FileText },
  { label: "Settings", href: "/settings", icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const [userEmail, setUserEmail] = useState<string>("admin@razorrecover.ai");

  useEffect(() => {
    if (typeof window !== "undefined") {
      const stored = localStorage.getItem("razorrecover_user");
      if (stored) {
        try {
          const parsed = JSON.parse(stored);
          if (parsed.email) setUserEmail(parsed.email);
        } catch {
          // Keep default email
        }
      }
    }
  }, []);

  const handleLogout = () => {
    removeAuthToken();
    router.push("/login");
  };

  return (
    <aside
      className="w-64 bg-[#0f172a] border-r border-slate-800 flex flex-col h-screen sticky top-0 z-30 select-none"
      role="navigation"
      aria-label="Main navigation"
    >
      {/* Brand Header */}
      <div className="p-5 border-b border-slate-800 flex items-center gap-3">
        <div
          className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 to-indigo-500 flex items-center justify-center shadow-lg shadow-blue-500/20"
          aria-hidden="true"
        >
          <Zap className="w-5 h-5 text-white" />
        </div>
        <div>
          <span className="font-bold text-white tracking-tight text-lg block">RazorRecover</span>
          <span className="text-xs text-slate-400 font-medium">Autonomous Fintech AI</span>
        </div>
      </div>

      {/* Navigation List */}
      <nav className="flex-1 p-4 space-y-1.5 overflow-y-auto" aria-label="Page navigation">
        <div className="px-3 pb-2 text-[11px] font-semibold tracking-wider text-slate-400 uppercase">
          Autonomous Agent Engine
        </div>
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.href;

          return (
            <Link
              key={item.href}
              href={item.href}
              aria-current={isActive ? "page" : undefined}
              className={`flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                isActive
                  ? "bg-blue-600/15 text-blue-400 border border-blue-500/30 shadow-sm"
                  : item.highlight
                  ? "text-blue-300 bg-blue-500/10 hover:bg-blue-500/20 border border-blue-500/20"
                  : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60 border border-transparent"
              }`}
            >
              <Icon
                className={`w-4 h-4 shrink-0 ${
                  isActive ? "text-blue-400" : item.highlight ? "text-blue-400" : "text-slate-400"
                }`}
                aria-hidden="true"
              />
              <span>{item.label}</span>
              {isActive && (
                <div
                  className="ml-auto w-1.5 h-1.5 rounded-full bg-blue-400 shadow-[0_0_8px_rgba(96,165,250,0.8)]"
                  aria-hidden="true"
                />
              )}
            </Link>
          );
        })}
      </nav>

      {/* User Profile & Logout Footer */}
      <div className="p-4 border-t border-slate-800/80 bg-slate-950/60 space-y-3">
        <div className="flex items-center gap-2 text-xs">
          <UserCheck className="w-4 h-4 text-emerald-400 shrink-0" aria-hidden="true" />
          <span className="font-mono text-slate-300 truncate" title={userEmail}>
            {userEmail}
          </span>
        </div>

        <button
          onClick={handleLogout}
          className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 border border-rose-500/30 text-rose-400 font-semibold text-xs transition-all active:scale-95"
          aria-label="Log out of RazorRecover"
        >
          <LogOut className="w-3.5 h-3.5" aria-hidden="true" />
          <span>Log Out</span>
        </button>
      </div>
    </aside>
  );
}
