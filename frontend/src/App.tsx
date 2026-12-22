import { useEffect, useState } from "react";
import { ApiError, listChats, type SavedChat } from "./api";
import { ChatPage } from "./ChatPage";
import { Login } from "./Login";

type Page =
  | { name: "loading" }
  | { name: "login" }
  | { name: "chat"; chats: SavedChat[] }
  | { name: "problem"; text: string };

/** Decides what to show: the login, or the chat page for someone who is logged in. */
export function App() {
  const [page, setPage] = useState<Page>({ name: "loading" });

  // Scripts cannot see the login cookie. Asking for the saved chats shows whether it is there.
  async function start() {
    try {
      setPage({ name: "chat", chats: await listChats() });
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      setPage(error.status === 401 ? { name: "login" } : { name: "problem", text: error.message });
    }
  }

  useEffect(() => {
    start();
  }, []);

  if (page.name === "login") return <Login onDone={start} />;
  if (page.name === "chat") {
    // Logging out removes this whole component, and every private value in it with it.
    return <ChatPage firstChats={page.chats} onLoggedOut={() => setPage({ name: "login" })} />;
  }
  if (page.name === "loading") {
    return (
      <p role="status" className="p-6 text-quiet">
        Loading
      </p>
    );
  }
  return (
    <div role="alert" className="p-6">
      <p className="text-alarm">{page.text}</p>
      <button
        type="button"
        onClick={start}
        className="mt-3 h-10 rounded-md border border-ink px-4 font-medium hover:bg-line active:bg-line/60 pointer-coarse:h-12"
      >
        Try again
      </button>
    </div>
  );
}
