/** Talks to the backend. */

export type ChatReply = {
  conversation_id: string;
  reply: string;
  masked_text: string;
  types: string[];
};

/** A problem with a text that can be shown to the user. */
export class ChatError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

const NOT_REACHABLE = "The app could not be reached. Is the backend running?";

export async function sendMessage(
  text: string,
  conversationId: string | null,
): Promise<ChatReply> {
  let response: Response;
  try {
    response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, conversation_id: conversationId }),
    });
  } catch {
    throw new ChatError(NOT_REACHABLE, 0);
  }
  const body = await response.json().catch(() => null);
  if (response.ok && body) return body;
  throw new ChatError(explain(body?.detail), response.status);
}

/** The backend sends one sentence, or a list of problems when the request itself was wrong. */
function explain(detail: unknown): string {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail[0]?.msg) return `This message was refused: ${detail[0].msg}.`;
  return NOT_REACHABLE;
}
