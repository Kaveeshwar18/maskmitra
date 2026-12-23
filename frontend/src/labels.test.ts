import { expect, test } from "vitest";
import { countLabels, pairUp, splitLabels, splitValues } from "./labels";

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

test("counts each label once", () => {
  expect(countLabels(["[PAN_1] and [PAN_1]", "[PAN_2], [REMOVED_PASSWORD]"])).toBe(3);
  expect(countLabels(["nothing here"])).toBe(0);
});

test("finds the value behind each label", () => {
  const typed = "mera naam Amit Verma hai, PAN ABCPE1234F.";
  expect(pairUp(typed, "mera naam [NAME_1] hai, PAN [PAN_1].")).toEqual([
    { value: "Amit Verma", label: "[NAME_1]", type: "NAME" },
    { value: "ABCPE1234F", label: "[PAN_1]", type: "PAN" },
  ]);
  expect(pairUp("Rocky@123", "[REMOVED_PASSWORD]")).toEqual([
    { value: "Rocky@123", label: "[REMOVED_PASSWORD]", type: "REMOVED" },
  ]);
});

test("gives no pairs when it cannot be sure where a value ends", () => {
  // Is the name "Amit" or "Amit Verma"? A wrong answer would mark the wrong words.
  expect(pairUp("Amit Verma 98765 43210", "[NAME_1] [PHONE_1]")).toEqual([]);
  expect(pairUp("Amit98765", "[NAME_1][PHONE_1]")).toEqual([]);
});

test("gives no pairs when the two texts do not belong together", () => {
  expect(pairUp("Call me", "Call me")).toEqual([]);
  expect(pairUp("Hello", "Call [PHONE_1]")).toEqual([]);
  expect(pairUp("Call , please", "Call [PHONE_1], please")).toEqual([]);
  expect(pairUp("Call 98 or write", "Call [PHONE_1] and [EMAIL_1]")).toEqual([]);
});

test("a long message is paired up at once", () => {
  const typed = Array.from({ length: 400 }, (_, index) => `item ${index}, `).join("");
  const masked = typed.replace(/\d+/g, "[PHONE_1]");
  const start = performance.now();
  pairUp(typed, `${masked}x`);
  pairUp(typed, masked);
  expect(performance.now() - start).toBeLessThan(200);
});

test("marks known values in a reply, but not inside another word", () => {
  const pairs = pairUp("Amit, PAN A.B+C", "[NAME_1], PAN [PAN_1]");
  expect(splitValues("Dear Amit, not Amitabh: A.B+C [EMAIL_1]", pairs)).toEqual([
    { text: "Dear ", type: null },
    { text: "Amit", type: "NAME", label: "[NAME_1]" },
    { text: ", not Amitabh: ", type: null },
    { text: "A.B+C", type: "PAN", label: "[PAN_1]" },
    { text: " ", type: null },
    { text: "[EMAIL_1]", type: "EMAIL" },
  ]);
});

test("the longer value wins", () => {
  const pairs = [...pairUp("Amit", "[NAME_1]"), ...pairUp("Amit Verma", "[NAME_2]")];
  expect(splitValues("Amit Verma", pairs)).toEqual([{ text: "Amit Verma", type: "NAME", label: "[NAME_2]" }]);
});
