import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, expect, test, vi } from "vitest";
import { getStats, type Stats } from "./api";
import { ChatPage } from "./ChatPage";
import { StatsView } from "./Dashboard";
import { showDay } from "./stats";

afterEach(() => vi.unstubAllGlobals());

const stats: Stats = {
  start: "2026-12-21",
  end: "2026-12-22",
  messages_checked: 1234,
  items_hidden: 6,
  by_type: { PHONE: 4, PASSWORD: 1, SOMETHING_NEW: 1 },
  by_day: [
    { day: "2026-12-21", messages: 1200, items: 5 },
    { day: "2026-12-22", messages: 34, items: 1 },
  ],
};

test("shows the totals, the types and every day", () => {
  const html = renderToStaticMarkup(<StatsView stats={stats} />);
  for (const text of ["1,234", "Phone", "Password", "SOMETHING_NEW", "21 Dec 2026", "1200"]) {
    expect(html).toContain(text);
  }
  expect(html).toContain("width:100%");
  expect(html).toContain("width:25%");
});

test("without hidden items it says so instead of drawing empty charts", () => {
  const html = renderToStaticMarkup(<StatsView stats={{ ...stats, items_hidden: 0, by_type: {} }} />);
  expect(html).toContain("Nothing was hidden in this time.");
  expect(html).not.toContain("by type");
});

test("only chosen filters are sent", async () => {
  const fetch = vi.fn(async (_path: string) => new Response(JSON.stringify(stats)));
  vi.stubGlobal("fetch", fetch);
  await getStats({ start: "", end: "", type: "" });
  await getStats({ start: "2026-12-01", end: "", type: "PAN" });
  expect(fetch.mock.calls.map(([path]) => path)).toEqual([
    "/api/admin/stats?",
    "/api/admin/stats?start=2026-12-01&type=PAN",
  ]);
});

test("only admins get the dashboard button", () => {
  const page = (onDashboard?: () => void) =>
    renderToStaticMarkup(
      <ChatPage firstChats={[]} onLoggedOut={() => {}} onDashboard={onDashboard} />,
    );
  expect(page(() => {})).toContain("Dashboard");
  expect(page()).not.toContain("Dashboard");
});

test("a day is never moved by a time zone", () => {
  expect(showDay("2026-12-22")).toBe("22 Dec 2026");
  expect(showDay("2026-12-01", false)).toBe("1 Dec");
});
