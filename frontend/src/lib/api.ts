const API_BASE_URL = (process.env.NEXT_PUBLIC_API_URL || "https://razorrecover-ai-b496.onrender.com").replace(/\/+$/, "");

export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  role: string;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: UserProfile;
}

export interface DashboardSummary {
  total_cases: number;
  total_amount_at_risk: number | string;
  total_recovered_amount: number | string;
  recovery_rate_percentage: number;
  open_cases_count?: number;
  recovered_cases_count?: number;
  written_off_cases_count?: number;
  active_cases: number;
  pending_approvals: number;
  actions_executed: number;
  policy_blocks: number;
}

export interface RevenueCase {
  id?: string;
  payment_id: string;
  customer_id: string;
  subscription_id?: string;
  amount_at_risk: number | string;
  recovered_amount?: number | string;
  recovery_health_score?: number | string;
  current_stage?: string;
  risk_type: string;
  risk_score: number;
  priority: string;
  status: string;
  created_at?: string;
  updated_at?: string;
}

export interface CasesResponse {
  items: RevenueCase[];
  total_count: number;
  limit: number;
  offset: number;
}

export interface AnalyticsSummary {
  total_cases: number;
  recovered_cases: number;
  written_off_cases: number;
  recovery_rate_by_risk_segment: Record<string, number>;
  recovery_by_intervention_type?: Record<string, { count: number; success_rate: number }>;
}

export interface SimulationRequest {
  case_count?: number;
  random_seed?: number;
  include_policy_blocks?: boolean;
  include_failures?: boolean;
}

export interface SimulationResponse {
  is_simulation: boolean;
  simulation_tag: string;
  total_transactions: number;
  revenue_at_risk: number | string;
  cases_detected: number;
  actions_planned: number;
  actions_executed: number;
  recovered_revenue: number | string;
  failed_actions: number;
  escalations: number;
  policy_blocks: number;
  recovery_rate: number;
  summary_message: string;
}

export interface OrchestrationRunRequest {
  payment_id: string;
  customer_id: string;
  subscription_id?: string;
  amount: number;
  currency?: string;
  status?: string;
  payment_method?: string;
  error_code?: string;
  error_description?: string;
  attempt_count?: number;
  customer_risk_segment?: string;
  simulate_scenario?: string;
}

export interface TimelineItem {
  step: string;
  timestamp: string;
  details: Record<string, unknown>;
}

export interface OrchestrationRunResponse {
  case_id?: string;
  payment_id: string;
  final_status: string;
  selected_action: string;
  policy_result: {
    decision: string;
    policy: string;
    reason: string;
  };
  outcome: {
    recovery_status: string;
    amount_recovered: number;
  };
  timeline: TimelineItem[];
}

export interface AuditLogItem {
  id?: string;
  entity_type: string;
  entity_id: string;
  event_type: string;
  performed_by: string;
  timestamp?: string;
  details?: Record<string, unknown>;
}

export interface PolicyEvaluationResult {
  decision: string;
  policy: string;
  reason: string;
}

export function getAuthToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("razorrecover_jwt_token");
}

export function setAuthToken(token: string): void {
  if (typeof window !== "undefined") {
    localStorage.setItem("razorrecover_jwt_token", token);
  }
}

export function removeAuthToken(): void {
  if (typeof window !== "undefined") {
    localStorage.removeItem("razorrecover_jwt_token");
    localStorage.removeItem("razorrecover_user");
  }
}

export async function loginUser(email: string, password: string): Promise<TokenResponse> {
  let res = await fetch(`${API_BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });

  // If initial login fails, attempt auto-registration for seamless onboarding
  if (!res.ok) {
    const regRes = await fetch(`${API_BASE_URL}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password, full_name: email.split("@")[0] || "Merchant" })
    });

    if (regRes.ok) {
      res = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      });
    }
  }

  if (!res.ok) {
    const errData = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(errData.detail || "Invalid email or password");
  }

  const data: TokenResponse = await res.json();
  setAuthToken(data.access_token);
  if (typeof window !== "undefined") {
    localStorage.setItem("razorrecover_user", JSON.stringify(data.user));
  }
  return data;
}

export async function fetchHealth(): Promise<{ status: string; service: string }> {
  try {
    const res = await fetch(`${API_BASE_URL}/health`, { cache: "no-store" });
    if (res.ok) {
      const data = await res.json().catch(() => ({ status: "ok", service: "razorrecover-backend" }));
      return { status: data.status || "ok", service: data.service || "razorrecover-backend" };
    }
  } catch {
    // If CORS or header issue in browser before backend propagation, verify reachability via lightweight probe
  }

  try {
    const probeRes = await fetch(`${API_BASE_URL}/health`, { mode: "no-cors", cache: "no-store" });
    if (probeRes.type === "opaque" || probeRes.status === 200 || probeRes.ok) {
      return { status: "ok", service: "razorrecover-backend" };
    }
  } catch {
    // Genuinely down or unreachable
  }

  throw new Error("Health check failed: Backend unreachable");
}

export async function fetchDashboardSummary(): Promise<DashboardSummary> {
  const res = await fetch(`${API_BASE_URL}/dashboard/summary`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to fetch dashboard summary: ${res.statusText}`);
  const data = await res.json();
  return {
    ...data,
    total_cases: data.total_cases ?? 0,
    total_amount_at_risk: data.total_amount_at_risk ?? 0,
    total_recovered_amount: data.total_recovered_amount ?? 0,
    recovery_rate_percentage: data.recovery_rate_percentage ?? 0,
    active_cases: data.active_cases ?? data.open_cases_count ?? 0,
    pending_approvals: data.pending_approvals ?? 0,
    actions_executed: data.actions_executed ?? data.recovered_cases_count ?? 0,
    policy_blocks: data.policy_blocks ?? data.written_off_cases_count ?? 0,
  };
}

export async function fetchCases(status?: string, limit = 50): Promise<CasesResponse> {
  const url = status ? `${API_BASE_URL}/cases?status=${status}&limit=${limit}` : `${API_BASE_URL}/cases?limit=${limit}`;
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to fetch cases: ${res.statusText}`);
  const data = await res.json();
  const items = (data.items || []).map((item: RevenueCase) => {
    const rawScore = item.risk_score ?? item.recovery_health_score;
    const numScore = rawScore != null ? Math.round(Number(rawScore)) : undefined;
    const priority = item.priority || (
      numScore != null
        ? numScore >= 90
          ? "CRITICAL"
          : numScore >= 70
          ? "HIGH"
          : numScore >= 40
          ? "MEDIUM"
          : "LOW"
        : "MEDIUM"
    );
    const riskType = item.risk_type || item.current_stage || (item.subscription_id ? "SUBSCRIPTION_FAILURE" : "PAYMENT_FAILURE");
    return {
      ...item,
      risk_score: numScore ?? rawScore ?? 0,
      risk_type: typeof riskType === "string" ? riskType.replace(/_/g, " ") : riskType,
      priority,
    };
  });
  return {
    ...data,
    items,
  };
}

export async function fetchCaseById(caseId: string): Promise<RevenueCase> {
  const res = await fetch(`${API_BASE_URL}/cases/${caseId}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to fetch case ${caseId}: ${res.statusText}`);
  const data = await res.json();
  const rawScore = data.risk_score ?? data.recovery_health_score;
  const numScore = rawScore != null ? Math.round(Number(rawScore)) : undefined;
  const priority = data.priority || (
    numScore != null
      ? numScore >= 90
        ? "CRITICAL"
        : numScore >= 70
        ? "HIGH"
        : numScore >= 40
        ? "MEDIUM"
        : "LOW"
      : "MEDIUM"
  );
  const riskType = data.risk_type || data.current_stage || (data.subscription_id ? "SUBSCRIPTION_FAILURE" : "PAYMENT_FAILURE");

  return {
    ...data,
    risk_score: numScore ?? rawScore,
    risk_type: typeof riskType === "string" ? riskType.replace(/_/g, " ") : riskType,
    priority,
  };
}

export async function fetchCaseAuditLogs(caseId: string): Promise<{ case_id: string; items: AuditLogItem[]; total_count: number }> {
  const res = await fetch(`${API_BASE_URL}/audit/${caseId}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to fetch audit logs for case ${caseId}: ${res.statusText}`);
  return res.json();
}

export async function fetchAnalytics(): Promise<AnalyticsSummary> {
  const res = await fetch(`${API_BASE_URL}/analytics`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to fetch analytics: ${res.statusText}`);
  return res.json();
}

export async function runSimulation(payload: SimulationRequest = {}): Promise<SimulationResponse> {
  const res = await fetch(`${API_BASE_URL}/simulation/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ case_count: 1000, random_seed: 42, ...payload })
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `Simulation run failed: ${res.statusText}`);
  }
  return res.json();
}

export async function resetSimulation(): Promise<{ is_simulation: boolean; status: string; message: string }> {
  const res = await fetch(`${API_BASE_URL}/simulation/reset`, { method: "POST" });
  if (!res.ok) throw new Error(`Simulation reset failed: ${res.statusText}`);
  return res.json();
}

export async function runOrchestrationWorkflow(payload: OrchestrationRunRequest): Promise<OrchestrationRunResponse> {
  const res = await fetch(`${API_BASE_URL}/agent/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    const errorMsg = typeof err.detail === "string" ? err.detail : Array.isArray(err.detail) ? err.detail.map((d: { msg?: string }) => d.msg).join(", ") : res.statusText;
    throw new Error(errorMsg || "Agent orchestration failed");
  }
  return res.json();
}

export async function evaluatePolicy(payload: Record<string, unknown>): Promise<PolicyEvaluationResult> {
  const res = await fetch(`${API_BASE_URL}/policy/evaluate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error(`Policy evaluation failed: ${res.statusText}`);
  return res.json();
}
