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
import { countLabels, pairUp } from "./labels";
import { Logo } from "./Logo";
import { SavedChats } from "./SavedChats";
import { TurnView } from "./TurnView";

type Props = {
  firstChats: SavedChat[];
  onLoggedOut: () => void;
  onDashboard?: () => void; // only for admins
};

const QUIET_BUTTON =
  "h-11 rounded-lg px-3 text-left font-medium whitespace-nowrap hover:bg-panel active:bg-panel/60 pointer-coarse:h-12";

export function ChatPage({ firstChats, onLoggedOut, onDashboard }: Props) {
  const [chat, tell] = useReducer(updateChat, EMPTY_CHAT);
  const [chats, setChats] = useState(firstChats);
  const [problem, setProblem] = useState("");
  const [menuIsOpen, setMenuIsOpen] = useState(false); // only matters on small screens
  const [hot, setHot] = useState<string | null>(null); // the label that somebody points at
  const lastId = useRef(0);
  const lastClick = useRef(0);
  const list = useRef<HTMLOListElement>(null);
  const busy = chat.turns.some((turn) => turn.state === "waiting");
  const answered = chat.turns.filter((turn) => turn.state === "answered");
  const known = answered.flatMap((turn) => pairUp(turn.typed, turn.maskedText));
  const hidden = countLabels(answered.map((turn) => turn.maskedText));

  // Show the newest message from its start, because a long reply is read from the top.
  useEffect(() => {
    list.current?.lastElementChild?.scrollIntoView({ block: "start" });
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
    setMenuIsOpen(false);
    tell({ type: "cleared" });
  }

  function open(id: string) {
    const click = ++lastClick.current;
    attempt(async () => {
      const messages = await openChat(id);
      if (click !== lastClick.current) return; // something else was clicked in the meantime
      tell({ type: "opened", conversationId: id, messages });
      setMenuIsOpen(false);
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
    <div className="flex h-dvh flex-col lg:grid lg:grid-cols-[17rem_minmax(0,1fr)]">
      <h1 className="sr-only">Chat with MaskMitra</h1>

      <aside className="relative z-10 flex min-h-0 flex-col lg:px-4 lg:pb-4">
        {/* All text in this column starts at one edge, 12 px inside the buttons. */}
        <div className="flex h-16 shrink-0 items-center justify-between px-5 lg:h-20 lg:px-3">
          <Logo />
          <button
            type="button"
            aria-expanded={menuIsOpen}
            aria-controls="menu"
            onClick={() => setMenuIsOpen(!menuIsOpen)}
            className={`${QUIET_BUTTON} -mr-3 lg:hidden`}
          >
            Menu
          </button>
        </div>
        <div
          id="menu"
          className={`${menuIsOpen ? "flex" : "hidden"} max-h-[80dvh] min-h-0 flex-col gap-5 bg-paper px-2 pb-4 max-lg:absolute max-lg:inset-x-0 max-lg:top-16 max-lg:shadow-xl lg:flex lg:max-h-none lg:flex-1 lg:p-0`}
        >
          <button
            type="button"
            onClick={startNew}
            className="flex h-12 shrink-0 items-center justify-between rounded-lg bg-ink px-3 font-medium text-panel transition-transform hover:-translate-y-px active:translate-y-0 motion-reduce:transition-none"
          >
            New chat
            <svg viewBox="0 0 16 16" className="size-4 fill-none stroke-current stroke-[1.5]" aria-hidden>
              <path d="M8 2.5v11M2.5 8h11" />
            </svg>
          </button>
          <nav aria-label="Saved chats" className="min-h-0 flex-1 overflow-y-auto">
            <SavedChats chats={chats} current={chat.conversationId} onOpen={open} onDelete={remove} />
          </nav>
          <div className="grid shrink-0 border-t border-line pt-3">
            {onDashboard && (
              <button type="button" onClick={onDashboard} className={QUIET_BUTTON}>
                Dashboard
              </button>
            )}
            <button
              type="button"
              onClick={() => attempt(async () => logOut().then(onLoggedOut))}
              className={QUIET_BUTTON}
            >
              Log out
            </button>
          </div>
        </div>
      </aside>

      <main className="two-sides flex min-h-0 flex-1 flex-col overflow-clip bg-panel md:mx-3 md:mb-3 md:rounded-2xl lg:my-3 lg:ml-0">
        {/* Each message repeats these headings for screen readers. */}
        <div aria-hidden className="hidden h-14 shrink-0 grid-cols-2 items-center font-display text-2xl tracking-tight md:grid">
          <span className="px-6 lg:px-8">Your side</span>
          <span className="px-6 text-panel lg:px-8">The AI’s side</span>
        </div>
        {problem && (
          <p role="alert" className="mx-5 mt-3 rounded-lg border border-alarm bg-panel p-3 font-medium text-alarm md:mx-6 lg:mx-8">
            {problem}
          </p>
        )}

        <div className="min-h-0 flex-1 overflow-y-auto">
          {chat.turns.length === 0 ? (
            <EmptyChat onPick={(text) => send(text)} />
          ) : (
            <ol ref={list} aria-live="polite">
              {chat.turns.map((turn, index) => (
                <TurnView
                  key={turn.id}
                  turn={turn}
                  known={known}
                  hot={hot}
                  onHot={setHot}
                  // Only the last message can be sent again, so the order stays right.
                  onRetry={index === chat.turns.length - 1 ? () => send(turn.typed, turn.id) : undefined}
                />
              ))}
            </ol>
          )}
        </div>

        <footer className="grid shrink-0 border-t border-line md:grid-cols-2 md:border-0">
          <div className="px-5 py-4 md:px-6 lg:px-8">
            <Composer busy={busy} onSend={(text) => send(text)} />
          </div>
          {/* As high as the box for writing, so both stand on one line. */}
          <p className="mt-4 hidden h-15.5 items-center px-6 text-panel/80 md:flex lg:px-8">
            {hidden > 0 && `Kept back in this chat: ${hidden} ${hidden === 1 ? "value" : "values"}`}
          </p>
        </footer>
      </main>
    </div>
  );
}
