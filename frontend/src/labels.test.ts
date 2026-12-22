import { expect, test } from "vitest";
import { splitLabels } from "./labels";

test("cuts labels out of the text and names their type", () => {
  expect(splitLabels("Call [PHONE_1] or [EMAIL_12].")).toEqual([
    { text: "Call ", type: null },
    { text: "[PHONE_1]", type: "PHONE" },
    { text: " or ", type: null },
    { text: "[EMAIL_12]", type: "EMAIL" },
    { text: ".", type: null },
  ]);
});

test("removed secrets have a type of their own", () => {
  expect(splitLabels("[REMOVED_API_KEY]")).toEqual([{ text: "[REMOVED_API_KEY]", type: "REMOVED" }]);
});

test("text that only resembles a label stays plain", () => {
  const text = "[phone_1] [PHONE] [NOTE_TO_SELF] PHONE_1";
  expect(splitLabels(text)).toEqual([{ text, type: null }]);
});

test("empty text gives no pieces", () => {
  expect(splitLabels("")).toEqual([]);
});
