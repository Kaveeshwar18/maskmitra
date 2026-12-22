import { useEffect, useReducer, useRef, useState } from "react";
import {
  ApiError,
  deleteChat,
  listChats,
  logOut,
  openChat,
  sendMessage,
  type SavedChat,
} from "./api";
import { EMPTY_CHAT, updateChat } from "./chat";
import { Composer } from "./Composer";
import { EmptyChat } from "./EmptyChat";
import { SavedChats } from "./SavedChats";
import { TurnView } from "./TurnView";
import { Wordmark } from "./Wordmark";

type Props = {
  firstChats: SavedChat[];
  onLoggedOut: () => void;
  onDashboard?: () => void; // only for admins
};

const HEADER_BUTTON =
  "h-10 rounded-md px-2 font-medium whitespace-nowrap hover:bg-line active:bg-line/60 pointer-coarse:h-12 md:px-3";

export function ChatPage({ firstChats, onLoggedOut, onDashboard }: Props) {
  const [chat, tell] = useReducer(updateChat, EMPTY_CHAT);
  const [chats, setChats] = useState(firstChats);
  const [problem, setProblem] = useState("");
  const [listIsOpen, setListIsOpen] = useState(false); // only matters on small screens
  const lastId = useRef(0);
  const lastClick = useRef(0);
  const end = useRef<HTMLDivElement>(null);
  const busy = chat.turns.some((turn) => turn.state === "waiting");

  // Keep the newest message in view.
  useEffect(() => {
    if (chat.turns.length > 0) end.current?.scrollIntoView({ block: "end" });
  }, [chat.turns]);

  /** Run something that can fail, and show the problem at the top of the page. */
  async function attempt(action: () => Promise<void>) {
    setProblem("");
    try {
      await action();
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (error.status === 401) onLoggedOut();
      else setProblem(error.message);
    }
  }

  async function send(text: string, id = ++lastId.current) {
    tell({ type: "sent", id, text });
    try {
      tell({ type: "answered", id, reply: await sendMessage(text, chat.conversationId) });
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      if (error.status === 401) onLoggedOut();
      else tell({ type: "failed", id, error });
      return;
    }
    if (!chat.conversationId) attempt(async () => setChats(await listChats()));
  }

  function startNew() {
    lastClick.current++; // a chat that is still loading must not replace the new one
    setProblem("");
    setListIsOpen(false);
    tell({ type: "cleared" });
  }

  function open(id: string) {
    const click = ++lastClick.current;
    attempt(async () => {
      const messages = await openChat(id);
      if (click !== lastClick.current) return; // something else was clicked in the meantime
      tell({ type: "opened", conversationId: id, messages });
      setListIsOpen(false);
    });
  }

  function remove(id: string) {
    if (!window.confirm("Delete this chat and its stored values? This cannot be undone.")) return;
    attempt(async () => {
      await deleteChat(id);
      setChats((chats) => chats.filter((chat) => chat.id !== id));
      if (chat.conversationId === id) startNew();
    });
  }

  return (
    <div className="mx-auto flex min-h-dvh max-w-7xl flex-col px-4 md:px-6">
      <header className="flex min-h-16 flex-wrap items-center">
        <Wordmark />
        <div className="ml-auto flex items-center">
          <button
            type="button"
            aria-expanded={listIsOpen}
            aria-controls="saved-chats"
            onClick={() => setListIsOpen(!listIsOpen)}
            className={`${HEADER_BUTTON} lg:hidden`}
          >
            Chats
          </button>
          {chat.turns.length > 0 && (
            <button type="button" onClick={startNew} className={HEADER_BUTTON}>
              New chat
            </button>
          )}
          {onDashboard && (
            <button type="button" onClick={onDashboard} className={HEADER_BUTTON}>
              Dashboard
            </button>
          )}
          <button
            type="button"
            onClick={() => attempt(async () => logOut().then(onLoggedOut))}
            className={HEADER_BUTTON}
          >
            Log out
          </button>
        </div>
      </header>

      {problem && (
        <p role="alert" className="py-3 text-alarm">
          {problem}
        </p>
      )}

      <div className="flex-1 lg:grid lg:grid-cols-[15rem_minmax(0,1fr)] lg:gap-10">
        <nav
          id="saved-chats"
          aria-label="Saved chats"
          className={`pb-6 lg:sticky lg:top-0 lg:block lg:max-h-dvh lg:self-start lg:overflow-y-auto ${listIsOpen ? "" : "hidden"}`}
        >
          <SavedChats chats={chats} current={chat.conversationId} onOpen={open} onDelete={remove} />
        </nav>

        <div className="flex min-h-[calc(100dvh-4rem)] min-w-0 flex-col">
          <main className="flex-1">
            {chat.turns.length === 0 ? (
              <EmptyChat onPick={(text) => send(text)} />
            ) : (
              <>
                <div
                  aria-hidden // each message repeats these headings for screen readers
                  className="sticky top-0 hidden grid-cols-2 border-b border-line bg-paper py-3 font-semibold md:grid"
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

          {/* A little wider than the messages, so nothing shows at its edges while they scroll. */}
          <footer className="sticky bottom-0 -mx-1 border-t border-line bg-paper px-1 py-4">
            <Composer busy={busy} onSend={(text) => send(text)} />
          </footer>
        </div>
      </div>
    </div>
  );
}
