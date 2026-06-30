import type { AccountResponse, DashboardLoadResult, PerformanceResponse, Trade } from "../types";

const API_BASE = import.meta.env.VITE_API_BASE ?? "/api/v1";
const API_KEY = import.meta.env.VITE_API_KEY;

async function requestJson<T>(path: string): Promise<T> {
  const headers: HeadersInit = {
    "Content-Type": "application/json"
  };
  if (API_KEY) {
    headers["X-API-Key"] = API_KEY;
  }

  const response = await fetch(`${API_BASE}${path}`, { headers });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`Request failed (${response.status}) ${path}: ${detail}`);
  }

  return (await response.json()) as T;
}

export async function loadDashboardSnapshot(): Promise<DashboardLoadResult> {
  const [performance, trades] = await Promise.all([
    requestJson<PerformanceResponse>("/performance"),
    requestJson<Trade[]>("/trades")
  ]);

  const fallbackBalance = estimateBalanceFromTrades(trades, performance);
  const warnings: string[] = [];

  let account: AccountResponse = {
    balance: fallbackBalance,
    connected: false
  };

  try {
    account = await requestJson<AccountResponse>("/account");
  } catch (error) {
    const message = error instanceof Error ? error.message : "Account endpoint unavailable";
    warnings.push(`Live MT5 account unavailable. Using estimated balance from trade history. ${message}`);
  }

  return {
    snapshot: {
      account,
      performance,
      trades
    },
    warnings
  };
}

function estimateBalanceFromTrades(trades: Trade[], performance: PerformanceResponse): number {
  if (trades.length === 0) {
    return 0;
  }

  const fallback = performance.net_profit;
  return Number.isFinite(fallback) ? fallback : 0;
}
