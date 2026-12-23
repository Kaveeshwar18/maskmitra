import { renderToStaticMarkup } from "react-dom/server";
import { expect, test } from "vitest";
import { ChatPage } from "./ChatPage";
import { Landing } from "./Landing";
import { Login } from "./Login";
import { Mascot } from "./Mascot";
import { plainText, TapedText, type Part } from "./TapedText";

const nothing = () => {};

test("the login asks for an email and a hidden password", () => {
  const html = renderToStaticMarkup(<Login onDone={nothing} />);
  expect(html).toContain('type="email"');
  expect(html).toContain('type="password"');
  expect(html).toContain("Create an account");
  expect(html).toContain("Try the demo");
  expect(html).toContain("Please use made-up data only.");
});

test("saved chats are listed, can be deleted, and their titles never run as HTML", () => {
  const title = "<b>call</b> [PHONE_1]";
  const html = renderToStaticMarkup(
    <ChatPage firstChats={[{ id: "abc", title, created_at: "" }]} onLoggedOut={nothing} />,
  );
  expect(html).toContain("Delete chat: &lt;b&gt;call&lt;/b&gt; [PHONE_1]");
  expect(html).not.toContain("<b>");
  expect(html).toContain("Log out");
});

test("without saved chats the list says so", () => {
  const html = renderToStaticMarkup(<ChatPage firstChats={[]} onLoggedOut={nothing} />);
  expect(html).toContain("Nothing saved yet.");
});

test("an example sends its real text, and a screen reader does not hear the label twice", () => {
  const parts: Part[] = ["Call ", { value: "98765 43210", type: "PHONE", label: "[PHONE_1]" }, "."];
  expect(plainText(parts)).toBe("Call 98765 43210.");
  const html = renderToStaticMarkup(<TapedText parts={parts} />);
  expect(html).toMatch(/aria-hidden="true"[^>]*bg-tape-phone[^>]*>\[PHONE_1\]/);
});

test("moving tape can be paused", () => {
  expect(renderToStaticMarkup(<Login onDone={nothing} />)).toContain("Pause animation");
});

test("two mascots never share their colours, so hiding one cannot break the other", () => {
  const html = renderToStaticMarkup(<><Mascot /><Mascot /></>);
  const names = [...html.matchAll(/ id="([^"]+)"/g)].map((match) => match[1]);
  expect(names.length).toBeGreaterThan(0);
  expect(new Set(names).size).toBe(names.length);
});

test("the start page names the limits, leads to the demo and fits the safety headers", () => {
  const html = renderToStaticMarkup(<Landing />);
  expect(html).toContain('href="/app/#demo"');
  expect(html).toContain("Please use made-up ones.");
  expect(html).toContain("MaskMitra finds 58% of them, Presidio 74%.");
  expect(html).not.toMatch(/ style=| on\w+=|<script/); // our Content-Security-Policy blocks all of these
});
