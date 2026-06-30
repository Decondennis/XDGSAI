import type { Trade } from "../types";
import { normalizeAiConfidence, toNumber } from "../lib/analytics";

type OpenTradesTableProps = {
  trades: Trade[];
};

function OpenTradesTable({ trades }: OpenTradesTableProps): JSX.Element {
  return (
    <section className="animate-rise rounded-2xl border border-slate-200 bg-card/90 p-5 shadow-panel">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-ink">Open Trades</h2>
        <span className="rounded-full bg-accent/10 px-3 py-1 text-xs font-medium text-accent">{trades.length} active</span>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[640px] text-sm">
          <thead>
            <tr className="text-left text-slate-500">
              <th className="pb-2">Symbol</th>
              <th className="pb-2">Direction</th>
              <th className="pb-2">Entry</th>
              <th className="pb-2">SL</th>
              <th className="pb-2">TP</th>
              <th className="pb-2">Lot</th>
              <th className="pb-2">AI</th>
            </tr>
          </thead>
          <tbody>
            {trades.map((trade) => (
              <tr key={trade.id} className="border-t border-slate-100 text-ink">
                <td className="py-3 font-medium">{trade.symbol}</td>
                <td className="py-3">{trade.direction}</td>
                <td className="py-3">{toNumber(trade.entry_price).toFixed(2)}</td>
                <td className="py-3">{trade.stop_loss ? toNumber(trade.stop_loss).toFixed(2) : "-"}</td>
                <td className="py-3">{trade.take_profit ? toNumber(trade.take_profit).toFixed(2) : "-"}</td>
                <td className="py-3">{toNumber(trade.lot_size).toFixed(2)}</td>
                <td className="py-3 font-medium">{normalizeAiConfidence(trade.ai_confidence).toFixed(1)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {trades.length === 0 ? <p className="pt-3 text-sm text-slate-500">No open positions currently.</p> : null}
    </section>
  );
}

export default OpenTradesTable;
