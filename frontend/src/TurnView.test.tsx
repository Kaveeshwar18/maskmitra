import { renderToStaticMarkup } from "react-dom/server";
import { expect, test } from "vitest";
import type { Turn } from "./chat";
import { TurnView } from "./TurnView";

const ATTACK = "<img src=x onerror=alert(1)>";

function show(turn: Turn, onRetry?: () => void): string {
  return renderToStaticMarkup(<TurnView turn={turn} onRetry={onRetry} />);
}

function answered(maskedText: string, reply = "Fine."): Turn {
  return { id: 1, typed: "Hello", state: "answered", maskedText, reply };
}

test("shows both versions of the message and the reply", () => {
  const html = show(answered("Hi [PHONE_1]", "Your number is 98765 43210"));
  for (const text of ["What you typed", "Hello", "What the AI saw", "[PHONE_1]", "98765 43210"]) {
    expect(html).toContain(text);
  }
});

test("HTML in any text is shown as text and never runs", () => {
  const html = show({ ...answered(ATTACK, ATTACK), typed: ATTACK });
  expect(html).not.toContain("<img");
  expect(html.match(/&lt;img src=x onerror=alert\(1\)&gt;/g)).toHaveLength(3);
});

test("each type of label has its own colour, and removed secrets are black", () => {
  const html = show(answered("[PHONE_1] [EMAIL_1] [REMOVED_PASSWORD] [TEXT_1]"));
  expect(html).toMatch(/bg-type-phone[^>]*><span[^>]*>\[PHONE_1\]/);
  expect(html).toMatch(/bg-type-email[^>]*><span[^>]*>\[EMAIL_1\]/);
  expect(html).toMatch(/bg-ink[^>]*><span[^>]*>\[REMOVED_PASSWORD\]/);
  expect(html).toMatch(/bg-type-other[^>]*><span[^>]*>\[TEXT_1\]/);
});

test("while waiting it says so", () => {
  const html = show({ id: 1, typed: "Hello", state: "waiting" });
  expect(html).toContain('role="status"');
  expect(html).toContain("Waiting for the AI");
});

test("a failed message explains the problem and can be sent again", () => {
  const failed: Turn = { id: 1, typed: "Hello", state: "failed", problem: "The AI did not answer." };
  const html = show(failed, () => {});
  expect(html).toContain('role="alert"');
  expect(html).toContain("The AI did not answer.");
  expect(html).toContain("Try again");
  expect(html).not.toContain("Reply, with");
  expect(show(failed)).not.toContain("Try again"); // an older message cannot be sent again
});
