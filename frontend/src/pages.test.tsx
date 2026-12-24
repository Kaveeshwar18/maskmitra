import { renderToStaticMarkup } from "react-dom/server";
import { expect, test } from "vitest";
import startPage from "../index.html?raw";
import { Board } from "./Board";
import { ChatPage } from "./ChatPage";
import { Login } from "./Login";

const nothing = () => {};

test("the login asks for an email and a hidden password", () => {
  const html = renderToStaticMarkup(<Login onDone={nothing} />);
  expect(html).toContain('type="email"');
  expect(html).toContain('type="password"');
  expect(html).toContain("Create an account");
  expect(html).toContain("Try the demo");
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

test("the empty chat shows what the AI would get of an example", () => {
  const html = renderToStaticMarkup(<ChatPage firstChats={[]} onLoggedOut={nothing} />);
  expect(html).toMatch(/bg-type-pan[^>]*>ABCPE1234F</);
  expect(html).toMatch(/bg-type-pan[^>]*><span[^>]*>\[PAN_1\]</);
  expect(html).toContain("No detector finds everything.");
});

test("the login page shows all ten types with their labels", () => {
  const html = renderToStaticMarkup(<Board />);
  expect(html.match(/<li/g)).toHaveLength(10);
  expect(html).toMatch(/98765 43210<.*bg-type-phone[^>]*>\[PHONE_1\]</);
  expect(html).toMatch(/bg-ink[^>]*>\[REMOVED_PASSWORD\]</);
});

test("the start page names the limits, leads to the demo and fits the safety headers", () => {
  const html = startPage;
  expect(html).toContain('href="/app/#demo"');
  expect(html).toContain("something private stayed visible in 7% of the messages.");
  expect(html).toContain("7 of 100 messages still show something.");
  expect(html).toMatch(/Names found[^]*?>93%<[^]*?>80%</);
  // Our Content-Security-Policy blocks styles and scripts that stand in the page itself.
  expect(html).not.toMatch(/ style=| on\w+=|<style|<script(?![^>]* src=)/);
});

test("no page calls itself fake or made up", () => {
  const login = renderToStaticMarkup(<Login onDone={nothing} />);
  const chat = renderToStaticMarkup(<ChatPage firstChats={[]} onLoggedOut={nothing} />);
  for (const html of [startPage, login, chat]) expect(html).not.toMatch(/made[- ]up|fake|student project/i);
});
