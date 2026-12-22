import { useEffect, useReducer, useRef } from "react";
import { ChatError, sendMessage } from "./api";
import { EMPTY_CHAT, updateChat } from "./chat";
import { Composer } from "./Composer";
import { EmptyChat } from "./EmptyChat";
import { TurnView } from "./TurnView";

export function App() {
  const [chat, tell] = useReducer(updateChat, EMPTY_CHAT);
  const lastId = useRef(0);
  const end = useRef<HTMLDivElement>(null);
  const busy = chat.turns.some((turn) => turn.state === "waiting");

  // Keep the newest message in view.
  useEffect(() => {
    if (chat.turns.length > 0) end.current?.scrollIntoView({ block: "end" });
  }, [chat.turns]);

  async function send(text: string, id = ++lastId.current) {
    tell({ type: "sent", id, text });
    try {
      const reply = await sendMessage(text, chat.conversationId);
      tell({ type: "answered", id, reply });
    } catch (error) {
      if (!(error instanceof ChatError)) throw error;
      tell({ type: "failed", id, error });
    }
  }

  return (
    <div className="mx-auto flex min-h-dvh max-w-5xl flex-col px-4 md:px-6">
      <header className="flex h-16 items-center justify-between">
        <h1 className="text-lg font-semibold">
          <span className="rounded-xs bg-tape-pan px-1 py-0.5">Mask</span>Mitra
        </h1>
        {chat.turns.length > 0 && (
          <button
            type="button"
            onClick={() => tell({ type: "cleared" })}
            className="h-10 rounded-md px-3 font-medium hover:bg-line active:bg-line/60 pointer-coarse:h-12"
          >
            New chat
          </button>
        )}
      </header>

      <main className="flex-1">
        {chat.turns.length === 0 ? (
          <EmptyChat onPick={(text) => send(text)} />
        ) : (
          <>
            <div
              aria-hidden // each message repeats these headings for screen readers
              className="sticky top-0 hidden grid-cols-2 border-b border-line bg-paper py-3 font-semibold md:-mx-6 md:grid md:px-6"
            >
              <span>What you typed</span>
              <span className="pl-6">What the AI saw</span>
            </div>
            <ol aria-live="polite">
              {chat.turns.map((turn, index) => (
                <TurnView
                  key={turn.id}
                  turn={turn}
                  // Only the last message can be sent again, so the order stays right.
                  onRetry={
                    index === chat.turns.length - 1 ? () => send(turn.typed, turn.id) : undefined
                  }
                />
              ))}
            </ol>
          </>
        )}
        {/* The margin leaves room for the message box, which stays at the bottom. */}
        <div ref={end} className="scroll-mb-40" />
      </main>

      {/* A little wider than the messages, so nothing shows at its edges while they scroll by. */}
      <footer className="sticky bottom-0 -mx-4 border-t border-line bg-paper px-4 py-4 md:-mx-6 md:px-6">
        <Composer busy={busy} onSend={(text) => send(text)} />
      </footer>
    </div>
  );
}
