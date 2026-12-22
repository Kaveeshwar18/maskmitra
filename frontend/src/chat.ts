/** What the page knows about the current chat, and how each event changes it. */

import type { ChatError, ChatReply } from "./api";

/** One message and what became of it. */
export type Turn = { id: number; typed: string } & (
  | { state: "waiting" }
  | { state: "answered"; maskedText: string; reply: string }
  | { state: "failed"; problem: string }
);

export type Chat = { conversationId: string | null; turns: Turn[] };

export type ChatEvent =
  | { type: "sent"; id: number; text: string }
  | { type: "answered"; id: number; reply: ChatReply }
  | { type: "failed"; id: number; error: ChatError }
  | { type: "cleared" };

export const EMPTY_CHAT: Chat = { conversationId: null, turns: [] };

export function updateChat(chat: Chat, event: ChatEvent): Chat {
  if (event.type === "cleared") return EMPTY_CHAT;

  if (event.type === "sent") {
    // A second try replaces the failed one, which is always the last turn.
    const earlier = chat.turns.filter((turn) => turn.id !== event.id);
    return { ...chat, turns: [...earlier, { id: event.id, typed: event.text, state: "waiting" }] };
  }

  // An answer can arrive after "New chat" was pressed. It belongs to nothing then.
  const turn = chat.turns.find((turn) => turn.id === event.id);
  if (!turn) return chat;
  const { id, typed } = turn;
  const replaceWith = (next: Turn) => chat.turns.map((turn) => (turn.id === id ? next : turn));

  if (event.type === "answered") {
    const { conversation_id, masked_text, reply } = event.reply;
    const answered: Turn = { id, typed, state: "answered", maskedText: masked_text, reply };
    return { conversationId: conversation_id, turns: replaceWith(answered) };
  }

  return {
    // 404 means the backend forgot this chat, so the next try has to start a new one.
    conversationId: event.error.status === 404 ? null : chat.conversationId,
    turns: replaceWith({ id, typed, state: "failed", problem: event.error.message }),
  };
}
