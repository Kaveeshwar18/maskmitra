import type { ReactNode } from "react";
import type { Turn } from "./chat";
import { MaskedText } from "./MaskedText";

type Props = { turn: Turn; onRetry?: () => void };

/** One message: what you typed beside what the AI saw, and the reply below. */
export function TurnView({ turn, onRetry }: Props) {
  return (
    <li className="rise border-b border-line py-6">
      <div className="grid gap-5 md:grid-cols-2 md:gap-0 md:divide-x md:divide-line">
        <section className="min-w-0 md:pr-6">
          {/* On a wide screen the two headings stand once, above the columns. */}
          <Heading className="md:sr-only">What you typed</Heading>
          <PlainText>{turn.typed}</PlainText>
        </section>

        <section className="min-w-0 md:pl-6">
          <Heading className="md:sr-only">What the AI saw</Heading>
          {turn.state === "waiting" && <Loading lines={1} text="Hiding your private data" />}
          {turn.state === "answered" && (
            <PlainText>
              <MaskedText text={turn.maskedText} />
            </PlainText>
          )}
          {turn.state === "failed" && (
            <div role="alert">
              <p className="text-alarm">{turn.problem}</p>
              {onRetry && (
                <button
                  type="button"
                  onClick={onRetry}
                  className="mt-3 h-10 rounded-md border border-ink px-4 font-medium hover:bg-line active:bg-line/60 pointer-coarse:h-12"
                >
                  Try again
                </button>
              )}
            </div>
          )}
        </section>
      </div>

      {turn.state !== "failed" && (
        <section className="mt-5 rounded-lg border border-line bg-panel p-5">
          <Heading>Reply, with your real values put back</Heading>
          {turn.state === "waiting" ? (
            <Loading lines={2} text="Waiting for the AI" />
          ) : (
            <div className="rise">
              <PlainText>{turn.reply}</PlainText>
            </div>
          )}
        </section>
      )}
    </li>
  );
}

function Heading({ children, className = "" }: { children: string; className?: string }) {
  return <h2 className={`mb-1 text-sm text-quiet ${className}`}>{children}</h2>;
}

/** React shows this as text and never as HTML, so a reply cannot run code in the page. */
function PlainText({ children }: { children: ReactNode }) {
  return <p className="leading-7 wrap-break-word whitespace-pre-wrap">{children}</p>;
}

function Loading({ lines, text }: { lines: number; text: string }) {
  return (
    <div role="status">
      <span className="text-quiet">{text}</span>
      {Array.from({ length: lines }, (_, index) => (
        <span
          key={index}
          className="sweep mt-3 block h-3 rounded-xs bg-line last:w-2/3"
        />
      ))}
    </div>
  );
}
