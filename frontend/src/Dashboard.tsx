import { useEffect, useState, type ReactNode } from "react";
import { ApiError, getStats, type Filters, type Stats } from "./api";
import { Logo } from "./Logo";
import { COLOURS } from "./Marked";
import { TrendChart } from "./TrendChart";
import { showDay, TYPE_NAMES } from "./stats";

type Props = { onBack: () => void; onLoggedOut: () => void };

const FIELD =
  "mt-1.5 block h-11 rounded-lg border border-line bg-panel px-3 font-normal hover:border-quiet focus:border-cobalt pointer-coarse:h-12";

/** Loads the numbers, and loads them again when a filter changes. */
export default function Dashboard({ onBack, onLoggedOut }: Props) {
  const [filters, setFilters] = useState<Filters>({ start: "", end: "", type: "" });
  const [stats, setStats] = useState<Stats | null>(null);
  const [problem, setProblem] = useState("");

  useEffect(() => {
    let current = true; // false once a newer filter was chosen, so an old answer is ignored
    getStats(filters).then(
      (stats) => {
        if (!current) return;
        setStats(stats);
        setProblem("");
      },
      (error) => {
        if (!current) return;
        if (!(error instanceof ApiError)) throw error;
        if (error.status === 401) onLoggedOut();
        else setProblem(error.message);
      },
    );
    return () => {
      current = false;
    };
  }, [filters]);

  const change = (part: Partial<Filters>) => setFilters({ ...filters, ...part });

  return (
    <div className="mx-auto min-h-dvh max-w-6xl px-4 pb-16 md:px-8">
      <header className="flex h-20 items-center justify-between text-cobalt">
        <Logo />
        <button
          type="button"
          onClick={onBack}
          className="h-11 rounded-lg px-3 font-medium text-ink hover:bg-panel active:bg-panel/60 pointer-coarse:h-12"
        >
          Back to chat
        </button>
      </header>

      <main>
        <div className="flex flex-wrap items-end justify-between gap-8 pt-6">
          <div>
            <h1 className="font-display text-5xl leading-none tracking-tight md:text-6xl">What stayed private</h1>
            <p className="mt-4 text-lg text-quiet">Counts only. Nobody can read a message here.</p>
          </div>
          <form className="flex flex-wrap gap-3 font-medium" aria-label="Filters">
            <label>
              From
              <input
                type="date"
                value={filters.start || stats?.start || ""}
                onChange={(event) => change({ start: event.target.value })}
                className={FIELD}
              />
            </label>
            <label>
              To
              <input
                type="date"
                value={filters.end || stats?.end || ""}
                onChange={(event) => change({ end: event.target.value })}
                className={FIELD}
              />
            </label>
            <label>
              Type
              <select
                value={filters.type}
                onChange={(event) => change({ type: event.target.value })}
                className={`${FIELD} min-w-36`}
              >
                <option value="">All types</option>
                {Object.entries(TYPE_NAMES).map(([type, name]) => (
                  <option key={type} value={type}>
                    {name}
                  </option>
                ))}
              </select>
            </label>
          </form>
        </div>

        {problem && (
          <p role="alert" className="mt-8 rounded-lg border border-alarm bg-panel p-4 font-medium text-alarm">
            {problem}
          </p>
        )}
        {!stats && !problem && (
          <p role="status" className="mt-8 text-quiet">
            Loading
          </p>
        )}
        {stats && !problem && <StatsView stats={stats} />}
      </main>
    </div>
  );
}

/** The numbers themselves. */
export function StatsView({ stats }: { stats: Stats }) {
  return (
    <div className="mt-10 grid gap-3 md:grid-cols-3">
      <dl className="contents">
        <Figure name="Items hidden" value={stats.items_hidden} className="bg-cobalt text-panel" />
        <Figure name="Messages checked" value={stats.messages_checked} className="bg-panel md:col-span-2" />
      </dl>

      {stats.items_hidden === 0 ? (
        <p className="rounded-2xl bg-panel p-6 text-lg md:col-span-3 md:p-8">Nothing was hidden in this time.</p>
      ) : (
        <>
          <Section title="Items hidden, by type">
            <TypeBars byType={stats.by_type} />
          </Section>
          <Section title="Items hidden, day by day">
            <TrendChart days={stats.by_day} />
          </Section>
        </>
      )}

      <details className="rounded-2xl bg-panel p-6 md:col-span-3 md:px-8">
        <summary className="w-fit cursor-pointer rounded-md font-medium">Show the days as a table</summary>
        <table className="mt-4 w-full max-w-lg text-left tabular-nums">
          <thead className="border-b border-line">
            <tr>
              <th className="py-3 font-medium">Day</th>
              <th className="py-3 text-right font-medium">Messages checked</th>
              <th className="py-3 text-right font-medium">Items hidden</th>
            </tr>
          </thead>
          <tbody>
            {stats.by_day.map(({ day, messages, items }) => (
              <tr key={day} className="border-b border-line last:border-0">
                <td className="py-3">{showDay(day)}</td>
                <td className="py-3 text-right">{messages}</td>
                <td className="py-3 text-right">{items}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </div>
  );
}

/** One bar per type. The length shows the number, and the colour belongs to the type. */
function TypeBars({ byType }: { byType: Record<string, number> }) {
  const most = Math.max(...Object.values(byType));
  return (
    <ul className="space-y-2">
      {Object.entries(byType).map(([type, count]) => (
        <li key={type} className="grid grid-cols-[7rem_minmax(0,1fr)] items-center gap-4">
          <span>{TYPE_NAMES[type] ?? type}</span>
          <span className="flex items-center gap-3 pr-16">
            <span
              className={`grow-in h-9 min-w-1 rounded-md ${COLOURS[type] ?? "bg-type-other"}`}
              style={{ width: `${(count / most) * 100}%` }}
            />
            <span className="-mr-16 font-medium tabular-nums">{count.toLocaleString("en-IN")}</span>
          </span>
        </li>
      ))}
    </ul>
  );
}

function Figure({ name, value, className }: { name: string; value: number; className: string }) {
  return (
    <div className={`rise flex min-h-56 flex-col justify-between rounded-2xl p-6 md:p-8 ${className}`}>
      <dt className="text-lg">{name}</dt>
      <dd className="font-display text-7xl leading-none tracking-tight lg:text-8xl">{value.toLocaleString("en-IN")}</dd>
    </div>
  );
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="rounded-2xl bg-panel p-6 md:col-span-3 md:p-8">
      <h2 className="mb-6 font-display text-2xl">{title}</h2>
      {children}
    </section>
  );
}
