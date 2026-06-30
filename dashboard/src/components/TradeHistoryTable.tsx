import type { Trade } from "../types";
import { toNumber } from "../lib/analytics";

type TradeHistoryTableProps = {
  trades: Trade[];
};

function TradeHistoryTable({ trades }: TradeHistoryTableProps): JSX.Element {
  return (
    <section className="animate-rise rounded-2xl border border-slate-200 bg-card/90 p-5 shadow-panel">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-ink">Trade History</h2>
        <span className="text-xs uppercase tracking-[0.15em] text-slate-500">Latest 25</span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[760px] text-sm">
          <thead>
            <tr className="text-left text-slate-500">
              <th className="pb-2">Time</th>
              <th className="pb-2">Symbol</th>
              <th className="pb-2">Side</th>
              <th className="pb-2">Strategy</th>
              <th className="pb-2">Entry</th>
              <th className="pb-2">Exit</th>
              <th className="pb-2">P/L</th>
            </tr>
          </thead>
          <tbody>
            {trades.map((trade) => {
              const pnl = toNumber(trade.profit_loss);
              return (
                <tr key={trade.id} className="border-t border-slate-100 text-ink">
                  <td className="py-3">{new Date(trade.created_at).toLocaleString()}</td>
                  <td className="py-3 font-medium">{trade.symbol}</td>
                  <td className="py-3">{trade.direction}</td>
                  <td className="py-3">{trade.strategy_name}</td>
                  <td className="py-3">{toNumber(trade.entry_price).toFixed(2)}</td>
                  <td className="py-3">{trade.exit_price ? toNumber(trade.exit_price).toFixed(2) : "-"}</td>
                  <td className={`py-3 font-semibold ${pnl >= 0 ? "text-emerald-600" : "text-red-600"}`}>{pnl.toFixed(2)}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      {trades.length === 0 ? <p className="pt-3 text-sm text-slate-500">No trade history available yet.</p> : null}
    </section>
  );
}

export default TradeHistoryTable;
