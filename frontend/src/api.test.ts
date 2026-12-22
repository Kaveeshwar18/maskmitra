import { afterEach, expect, test, vi } from "vitest";
import { listChats, logOut, sendMessage } from "./api";

afterEach(() => vi.unstubAllGlobals());

function backendAnswers(status: number, body: string) {
  const fetch = vi.fn(async () => new Response(body, { status }));
  vi.stubGlobal("fetch", fetch);
  return fetch;
}

test("sends the message and the conversation, and returns the reply", async () => {
  const answer = { conversation_id: "abc", reply: "Hi", masked_text: "Hello", types: [] };
  const fetch = backendAnswers(200, JSON.stringify(answer));

  expect(await sendMessage("Hello", "abc")).toEqual(answer);
  expect(fetch).toHaveBeenCalledWith(
    "/api/chat",
    expect.objectContaining({ body: '{"text":"Hello","conversation_id":"abc"}' }),
  );
});

test.each([
  [502, '{"detail":"The AI did not answer."}', "The AI did not answer."],
  [422, '{"detail":[{"msg":"String is too long"}]}', "This was refused: String is too long."],
  [500, "", "The app could not be reached. Is the backend running?"],
  [502, "<html>Bad gateway</html>", "The app could not be reached. Is the backend running?"],
])("error %i is explained in words", async (status, body, message) => {
  backendAnswers(status, body);
  await expect(sendMessage("Hello", null)).rejects.toMatchObject({ message, status });
});

test("no connection is explained in words", async () => {
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
  await expect(sendMessage("Hello", null)).rejects.toThrow("Is the backend running?");
});

test("an empty list and an answer without content are both fine", async () => {
  backendAnswers(200, "[]");
  expect(await listChats()).toEqual([]);
  vi.stubGlobal("fetch", async () => new Response(null, { status: 204 }));
  expect(await logOut()).toBeUndefined();
});

test("a missing login can be told apart from other problems", async () => {
  backendAnswers(401, '{"detail":"Please log in."}');
  await expect(listChats()).rejects.toMatchObject({ status: 401 });
});
