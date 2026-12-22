import { expect, test } from "vitest";
import { ChatError, type ChatReply } from "./api";
import { EMPTY_CHAT, updateChat, type ChatEvent } from "./chat";

const reply: ChatReply = {
  conversation_id: "abc",
  reply: "Your PAN is ABCDE1234F",
  masked_text: "My PAN is [PAN_1]",
  types: ["PAN"],
};
const sent: ChatEvent = { type: "sent", id: 1, text: "My PAN is ABCDE1234F" };

function after(...events: ChatEvent[]) {
  return events.reduce(updateChat, EMPTY_CHAT);
}

test("a sent message waits for its answer", () => {
  expect(after(sent).turns).toEqual([{ id: 1, typed: "My PAN is ABCDE1234F", state: "waiting" }]);
});

test("an answer fills the turn and remembers the conversation", () => {
  expect(after(sent, { type: "answered", id: 1, reply })).toEqual({
    conversationId: "abc",
    turns: [
      {
        id: 1,
        typed: "My PAN is ABCDE1234F",
        state: "answered",
        maskedText: "My PAN is [PAN_1]",
        reply: "Your PAN is ABCDE1234F",
      },
    ],
  });
});

test("a failed message keeps its text, and trying again replaces it", () => {
  const failed: ChatEvent = { type: "failed", id: 1, error: new ChatError("No answer", 502) };
  expect(after(sent, failed).turns).toEqual([
    { id: 1, typed: "My PAN is ABCDE1234F", state: "failed", problem: "No answer" },
  ]);
  expect(after(sent, failed, sent).turns).toHaveLength(1);
  expect(after(sent, failed, sent).turns[0]?.state).toBe("waiting");
});

test("a forgotten conversation is started again, other errors keep it", () => {
  const second: ChatEvent = { type: "sent", id: 2, text: "And now?" };
  const fail = (status: number): ChatEvent => ({
    type: "failed",
    id: 2,
    error: new ChatError("Problem", status),
  });
  const answered: ChatEvent = { type: "answered", id: 1, reply };
  expect(after(sent, answered, second, fail(404)).conversationId).toBeNull();
  expect(after(sent, answered, second, fail(502)).conversationId).toBe("abc");
});

test("an answer that arrives after New chat is ignored", () => {
  expect(after(sent, { type: "cleared" }, { type: "answered", id: 1, reply })).toEqual(EMPTY_CHAT);
});
