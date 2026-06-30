import { useEffect, useMemo, useState } from "react";

import EquityCurveChart from "./components/EquityCurveChart";
import KpiCard from "./components/KpiCard";
import OpenTradesTable from "./components/OpenTradesTable";
import TradeHistoryTable from "./components/TradeHistoryTable";
import { buildEquityCurve, formatMoney, formatPercent, getAverageOpenAiConfidence, getMaxDrawdownPercent, getOpenTrades } from "./lib/analytics";
import { loadDashboardSnapshot } from "./lib/api";
import type { DashboardSnapshot } from "./types";

function App(): JSX.Element {
  const [snapshot, setSnapshot] = useState<DashboardSnapshot | null>(null);
  const [warnings, setWarnings] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const run = async (): Promise<void> => {
      try {
        setError(null);
        const data = await loadDashboardSnapshot();
        setSnapshot(data.snapshot);
        setWarnings(data.warnings);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Dashboard request failed");
      } finally {
        setIsLoading(false);
      }
    };

    void run();
  }, []);

  const openTrades = useMemo(() => getOpenTrades(snapshot?.trades ?? []), [snapshot?.trades]);
  const avgAiConfidence = useMemo(() => getAverageOpenAiConfidence(snapshot?.trades ?? []), [snapshot?.trades]);
  const equityCurve = useMemo(
    () => buildEquityCurve(snapshot?.trades ?? [], snapshot?.account.balance ?? 0),
    [snapshot?.account.balance, snapshot?.trades]
  );
  const drawdown = useMemo(() => getMaxDrawdownPercent(equityCurve), [equityCurve]);
  const tradeHistory = useMemo(
    () => [...(snapshot?.trades ?? [])].sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()).slice(0, 25),
    [snapshot?.trades]
  );

  return (
    <div className="min-h-screen bg-canvas text-ink">
      <div className="pointer-events-none fixed inset-0 -z-10">
        <div className="absolute left-[-10%] top-[-18%] h-96 w-96 rounded-full bg-accent/15 blur-3xl" />
        <div className="absolute bottom-[-20%] right-[-8%] h-[30rem] w-[30rem] rounded-full bg-gold/20 blur-3xl" />
      </div>

      <main className="mx-auto w-full max-w-7xl px-4 pb-12 pt-7 sm:px-6 lg:px-8">
        <header className="mb-8 animate-rise rounded-3xl border border-slate-200/80 bg-white/80 p-6 shadow-panel backdrop-blur-sm">
          <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Gold Sentinel AI</p>
          <div className="mt-2 flex flex-wrap items-end justify-between gap-3">
            <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">Professional Trade Operations Dashboard</h1>
            <button
              className="rounded-full border border-accent/30 bg-accent px-4 py-2 text-sm font-medium text-white transition hover:bg-accent/90"
              onClick={() => window.location.reload()}
              type="button"
            >
              Refresh
            </button>
          </div>
        </header>

        {isLoading ? <PanelMessage title="Loading" text="Syncing account and trade telemetry from FastAPI..." /> : null}
        {error ? <PanelMessage title="Connection Error" text={error} tone="error" /> : null}
        {!error && warnings.map((warning) => <PanelMessage key={warning} title="Data Warning" text={warning} tone="warn" />)}

        {!isLoading && !error && snapshot ? (
          <>
            <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
              <KpiCard title="Account Balance" value={formatMoney(snapshot.account.balance)} tone="gold" />
              <KpiCard title="Open Trades" value={`${openTrades.length}`} subtitle="Live positions" tone="accent" />
              <KpiCard title="AI Confidence" value={formatPercent(avgAiConfidence)} subtitle="Average of open trades" />
              <KpiCard title="Win Rate" value={formatPercent(snapshot.performance.win_rate)} subtitle={`${snapshot.performance.wins}/${snapshot.performance.total_trades} closed`} />
              <KpiCard title="Max Drawdown" value={formatPercent(drawdown)} subtitle="From equity curve" />
            </section>

            <div className="mt-6 grid gap-6 xl:grid-cols-[1.2fr_1fr]">
              <EquityCurveChart points={equityCurve} />
              <OpenTradesTable trades={openTrades} />
            </div>

            <div className="mt-6">
              <TradeHistoryTable trades={tradeHistory} />
            </div>
          </>
        ) : null}
      </main>
    </div>
  );
}

type PanelMessageProps = {
  title: string;
  text: string;
  tone?: "default" | "error" | "warn";
};

function PanelMessage({ title, text, tone = "default" }: PanelMessageProps): JSX.Element {
  const toneClass =
    tone === "error"
      ? "border-red-200 bg-red-50 text-red-700"
      : tone === "warn"
        ? "border-amber-200 bg-amber-50 text-amber-800"
        : "border-slate-200 bg-white text-slate-700";

  return (
    <div className={`mb-4 rounded-xl border p-4 ${toneClass}`}>
      <p className="font-semibold">{title}</p>
      <p className="mt-1 text-sm">{text}</p>
    </div>
  );
}

export default App;
