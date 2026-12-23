import { renderToStaticMarkup } from "react-dom/server";
import { expect, test } from "vitest";
import { ChatPage } from "./ChatPage";
import { Login } from "./Login";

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
