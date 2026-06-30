type KpiCardProps = {
  title: string;
  value: string;
  tone?: "default" | "accent" | "gold";
  subtitle?: string;
};

const toneMap: Record<NonNullable<KpiCardProps["tone"]>, string> = {
  default: "border-slate-200",
  accent: "border-accent/40 bg-accent/5",
  gold: "border-gold/40 bg-gold/5"
};

function KpiCard({ title, value, tone = "default", subtitle }: KpiCardProps): JSX.Element {
  return (
    <article
      className={`animate-rise rounded-2xl border ${toneMap[tone]} bg-card/90 p-5 shadow-panel backdrop-blur-sm`}
    >
      <p className="text-xs uppercase tracking-[0.18em] text-slate-500">{title}</p>
      <p className="mt-3 text-3xl font-semibold text-ink">{value}</p>
      {subtitle ? <p className="mt-2 text-sm text-slate-500">{subtitle}</p> : null}
    </article>
  );
}

export default KpiCard;
