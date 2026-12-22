/** Talks to the backend. The browser adds the login cookie by itself, and scripts cannot read it. */

export type ChatReply = {
  conversation_id: string;
  reply: string;
  masked_text: string;
  types: string[];
};

export type SavedChat = { id: string; title: string; created_at: string };

/** A saved message, as the AI saw it and with the real values put back. */
export type SavedMessage = { role: string; masked_text: string; text: string };

/** A problem with a text that can be shown to the user. */
export class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

const NOT_REACHABLE = "The app could not be reached. Is the backend running?";

export function sendMessage(text: string, conversationId: string | null): Promise<ChatReply> {
  return request("POST", "/api/chat", { text, conversation_id: conversationId });
}

export function listChats(): Promise<SavedChat[]> {
  return request("GET", "/api/conversations");
}

export function openChat(id: string): Promise<SavedMessage[]> {
  return request("GET", `/api/conversations/${id}`);
}

export function deleteChat(id: string): Promise<void> {
  return request("DELETE", `/api/conversations/${id}`);
}

export function logIn(email: string, password: string): Promise<void> {
  return request("POST", "/api/auth/login", { email, password });
}

export function register(email: string, password: string): Promise<void> {
  return request("POST", "/api/auth/register", { email, password });
}

export function logOut(): Promise<void> {
  return request("POST", "/api/auth/logout");
}

async function request<Answer>(method: string, path: string, body?: object): Promise<Answer> {
  let response: Response;
  try {
    response = await fetch(path, {
      method,
      headers: { "Content-Type": "application/json" },
      body: body && JSON.stringify(body),
    });
  } catch {
    throw new ApiError(NOT_REACHABLE, 0);
  }
  if (response.status === 204) return undefined as Answer; // done, with nothing to send back
  const answer = await response.json().catch(() => null);
  if (response.ok && answer) return answer;
  throw new ApiError(explain(answer?.detail), response.status);
}

/** The backend sends one sentence, or a list of problems when the request itself was wrong. */
function explain(detail: unknown): string {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail[0]?.msg) return `This was refused: ${detail[0].msg}.`;
  return NOT_REACHABLE;
}
