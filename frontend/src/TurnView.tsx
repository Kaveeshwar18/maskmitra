import type { ReactNode } from "react";
import type { Turn } from "./chat";
import { countLabels, pairUp, splitLabels, splitValues, type Pair } from "./labels";
import { Marked } from "./Marked";

type Props = {
  turn: Turn;
  known?: Pair[]; // the values and labels of the whole chat
  hot?: string | null;
  onHot?: (label: string | null) => void;
  onRetry?: () => void;
};

/** One message: what you typed and the reply on your side, and what the AI saw on its own side. */
export function TurnView({ turn, known = [], hot, onHot, onRetry }: Props) {
  const own = turn.state === "answered" ? pairUp(turn.typed, turn.maskedText) : [];
  const pairs = [...known, ...own];
  const marks = { hot, onHot };
  return (
    <li className="rise grid md:grid-cols-2 md:grid-rows-[auto_1fr]">
      <section className="min-w-0 px-5 pt-6 md:px-6 lg:px-8">
        <Heading>What you typed</Heading>
        <PlainText>
          <Marked pieces={splitValues(turn.typed, pairs)} {...marks} />
        </PlainText>
      </section>

      <section className="min-w-0 bg-cobalt p-5 text-panel max-md:mx-5 max-md:mt-4 max-md:rounded-2xl md:row-span-2 md:bg-transparent md:px-6 md:pt-6 lg:px-8">
        <Heading>What the AI saw</Heading>
        {turn.state === "waiting" && <Working text="Hiding your private data" />}
        {turn.state === "failed" && <PlainText>There is no copy, because this message failed.</PlainText>}
        {turn.state === "answered" && (
          <>
            <PlainText>
              <Marked pieces={splitLabels(turn.maskedText)} arriving {...marks} />
            </PlainText>
            <p className="mt-4 text-sm text-panel/80">{keptBack(countLabels([turn.maskedText]))}</p>
          </>
        )}
      </section>

      <section className="min-w-0 px-5 pt-4 pb-6 md:px-6 lg:px-8">
        {turn.state === "failed" ? (
          <div role="alert" className="rounded-2xl border border-alarm p-5">
            <p className="font-medium text-alarm">{turn.problem}</p>
            {onRetry && (
              <button
                type="button"
                onClick={onRetry}
                className="mt-4 h-10 rounded-lg border border-ink px-4 font-medium hover:bg-paper pointer-coarse:h-12"
              >
                Try again
              </button>
            )}
          </div>
        ) : (
          <div className="rounded-2xl bg-paper p-5">
            <Heading>Reply, with your real values put back</Heading>
            {turn.state === "waiting" ? (
              <Working text="Waiting for the AI" />
            ) : (
              <PlainText>
                <Marked pieces={splitValues(turn.reply, pairs)} {...marks} />
              </PlainText>
            )}
          </div>
        )}
      </section>
    </li>
  );
}

/** Says how much was hidden. "Nothing" is worth a warning, because no detector finds everything. */
function keptBack(labels: number): string {
  if (labels === 0) return "Nothing was hidden here. The AI got your text as it is.";
  return labels === 1 ? "1 value stayed with you." : `${labels} values stayed with you.`;
}

function Heading({ children }: { children: string }) {
  return <h2 className="mb-1.5 text-sm font-medium opacity-70">{children}</h2>;
}

/** React shows this as text and never as HTML, so a reply cannot run code in the page. */
function PlainText({ children }: { children: ReactNode }) {
  return <p className="text-lg leading-8 wrap-break-word whitespace-pre-wrap">{children}</p>;
}

function Working({ text }: { text: string }) {
  return (
    <div role="status" className="text-lg leading-8">
      {text}
      <span className="mt-2 block h-1.5 overflow-clip rounded-full bg-current/15">
        <span className="scan block h-full w-1/2 rounded-full bg-current" />
      </span>
    </div>
  );
}
