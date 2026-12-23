import { useEffect, useState, type ReactNode } from "react";
import { ApiError, getStats, type Filters, type Stats } from "./api";
import { COLOURS } from "./MaskedText";
import { TrendChart } from "./TrendChart";
import { showDay, TYPE_NAMES } from "./stats";
import { Wordmark } from "./Wordmark";

type Props = { onBack: () => void; onLoggedOut: () => void };

const FIELD = "mt-1 block h-10 rounded-md border border-quiet bg-panel px-3 pointer-coarse:h-12";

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
    <div className="mx-auto min-h-dvh max-w-5xl px-4 pb-16 md:px-6">
      <header className="flex h-16 items-center justify-between">
        <Wordmark />
        <button
          type="button"
          onClick={onBack}
          className="h-10 rounded-md px-3 font-medium hover:bg-line active:bg-line/60 pointer-coarse:h-12"
        >
          Back to chat
        </button>
      </header>

      <main>
        <h2 className="mt-4 text-4xl font-semibold tracking-tight md:text-5xl">What was protected</h2>
        <p className="mt-2 text-quiet">Counts only. Nobody can read a message here.</p>

        <form className="mt-8 flex flex-wrap gap-4 font-medium" aria-label="Filters">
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
              className={FIELD}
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

        {problem && (
          <p role="alert" className="mt-6 text-alarm">
            {problem}
          </p>
        )}
        {!stats && !problem && (
          <p role="status" className="mt-6 text-quiet">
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
    <>
      <dl className="mt-10 flex flex-wrap gap-4">
        <Figure name="Messages checked" value={stats.messages_checked} />
        <Figure name="Items hidden" value={stats.items_hidden} />
      </dl>

      {stats.items_hidden === 0 ? (
        <p className="mt-10 text-quiet">Nothing was hidden in this time.</p>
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

      <details className="mt-10">
        <summary className="w-fit cursor-pointer py-2 font-medium">Show the days as a table</summary>
        <table className="mt-2 w-full max-w-md text-left tabular-nums">
          <thead className="border-b border-line">
            <tr>
              <th className="py-2">Day</th>
              <th className="py-2 text-right">Messages checked</th>
              <th className="py-2 text-right">Items hidden</th>
            </tr>
          </thead>
          <tbody>
            {stats.by_day.map(({ day, messages, items }) => (
              <tr key={day} className="border-b border-line">
                <td className="py-2">{showDay(day)}</td>
                <td className="py-2 text-right">{messages}</td>
                <td className="py-2 text-right">{items}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </>
  );
}

/** One bar per type. The length shows the number, and the tape colour belongs to the name. */
function TypeBars({ byType }: { byType: Record<string, number> }) {
  const most = Math.max(...Object.values(byType));
  return (
    <ul className="space-y-3">
      {Object.entries(byType).map(([type, count]) => (
        <li key={type} className="grid grid-cols-[6rem_minmax(0,1fr)] items-center gap-3">
          <span
            className={`w-fit rounded-xs px-1 py-0.5 ${COLOURS[type] ?? "bg-tape-other"}`}
          >
            {TYPE_NAMES[type] ?? type}
          </span>
          <span className="flex items-center gap-2 pr-16">
            <span
              className="grow-bar h-5 min-w-1 rounded-r-sm bg-ember"
              style={{ width: `${(count / most) * 100}%` }}
            />
            <span className="-mr-16 tabular-nums">{count.toLocaleString("en-IN")}</span>
          </span>
        </li>
      ))}
    </ul>
  );
}

function Figure({ name, value }: { name: string; value: number }) {
  return (
    <div className="rise flex flex-col-reverse rounded-2xl bg-peach px-8 py-6">
      <dt>{name}</dt>
      <dd className="text-6xl font-semibold tracking-tight">{value.toLocaleString("en-IN")}</dd>
    </div>
  );
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="mt-4 rounded-2xl bg-panel p-6 md:p-8">
      <h3 className="mb-4 text-lg font-semibold">{title}</h3>
      {children}
    </section>
  );
}
