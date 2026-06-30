export type AccountResponse = {
  balance: number;
  connected: boolean;
};

export type PerformanceResponse = {
  total_trades: number;
  wins: number;
  losses: number;
  win_rate: number;
  gross_profit: number;
  gross_loss: number;
  net_profit: number;
};

export type Trade = {
  id: number;
  symbol: string;
  direction: "BUY" | "SELL" | string;
  entry_price: string;
  exit_price: string | null;
  stop_loss: string | null;
  take_profit: string | null;
  lot_size: string;
  profit_loss: string | null;
  risk_reward: string | null;
  strategy_name: string;
  ai_confidence: string | null;
  created_at: string;
};

export type DashboardSnapshot = {
  account: AccountResponse;
  performance: PerformanceResponse;
  trades: Trade[];
};

export type DashboardLoadResult = {
  snapshot: DashboardSnapshot;
  warnings: string[];
};

export type EquityPoint = {
  label: string;
  equity: number;
};
