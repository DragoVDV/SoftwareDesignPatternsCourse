import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { App } from "../App";
import { ACHIEVEMENTS, CHALLENGE, PROFILE } from "../test/fixtures";
import { loginAs, mockApi, renderApp, TEST_USER } from "../test/utils";

const ME = { ...TEST_USER, profile: PROFILE };
const NO_NOTIFICATIONS = { items: [], total: 0, unread: 0 };

describe("achievements", () => {
  it("separates earned and locked achievements with progress", async () => {
    loginAs();
    mockApi({
      "GET /me": ME,
      "GET /notifications": NO_NOTIFICATIONS,
      "GET /achievements": ACHIEVEMENTS,
    });
    renderApp(<App />, { route: "/achievements" });

    expect(await screen.findByRole("heading", { name: "Отримані (1 з 2)" })).toBeInTheDocument();
    expect(screen.getByRole("progressbar", { name: "Спалені ккал" })).toHaveAttribute(
      "aria-valuenow",
      "64",
    );
  });
});

describe("leaderboard", () => {
  it("reloads when the metric changes and highlights my row", async () => {
    loginAs();
    const fetchSpy = mockApi({
      "GET /me": ME,
      "GET /notifications": NO_NOTIFICATIONS,
      "GET /leaderboard": (url: URL) => ({
        by: url.searchParams.get("by"),
        period: url.searchParams.get("period"),
        entries: [{ rank: 1, user_id: 1, display_name: "Олена", score: 12 }],
        me: { rank: 1, user_id: 1, display_name: "Олена", score: 12 },
      }),
    });
    renderApp(<App />, { route: "/leaderboard" });

    expect(await screen.findByText("#1")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Тренування" }));
    await userEvent.click(screen.getByRole("button", { name: "Місяць" }));

    const urls = fetchSpy.mock.calls.map(([url]) => String(url));
    expect(urls).toContain("/api/leaderboard?by=workouts&period=month");
    expect(await screen.findByRole("row", { name: /Олена 12 трен\./ })).toHaveClass(
      "row--highlight",
    );
  });
});

describe("challenges", () => {
  it("joins a challenge and shows the progress bar", async () => {
    loginAs();
    let joined = false;
    mockApi({
      "GET /me": ME,
      "GET /notifications": NO_NOTIFICATIONS,
      "GET /challenges": () => [{ ...CHALLENGE, joined, participants: joined ? 5 : 4 }],
      "POST /challenges/3/join": () => {
        joined = true;
        return { ...CHALLENGE, joined: true };
      },
    });
    renderApp(<App />, { route: "/challenges" });

    await userEvent.click(await screen.findByRole("button", { name: "Приєднатися" }));

    expect(await screen.findByRole("progressbar")).toBeInTheDocument();
    expect(screen.getByText(/учасників: 5/)).toBeInTheDocument();
  });
});

describe("reminders", () => {
  it("creates, toggles and deletes reminders", async () => {
    loginAs();
    const requests: string[] = [];
    let reminders = [{ id: 1, day_of_week: 2, time: "07:30:00", channel: "EMAIL", active: true }];
    mockApi({
      "GET /me": ME,
      "GET /notifications": NO_NOTIFICATIONS,
      "GET /reminders": () => reminders,
      "POST /reminders": (_url: URL, init: RequestInit) => {
        requests.push(`POST ${String(init.body)}`);
        reminders = [...reminders, { ...JSON.parse(String(init.body)), id: 2 }];
        return reminders[1];
      },
      "PUT /reminders/1": (_url: URL, init: RequestInit) => {
        requests.push(`PUT ${String(init.body)}`);
        return reminders[0];
      },
      "DELETE /reminders/1": () => {
        requests.push("DELETE");
        return new Response(null, { status: 204 });
      },
    });
    renderApp(<App />, { route: "/reminders" });

    expect(await screen.findByRole("cell", { name: "Середа" })).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Додати нагадування" }));
    expect(await screen.findAllByRole("cell", { name: "Понеділок" })).toHaveLength(1);

    await userEvent.click(screen.getAllByRole("checkbox")[0]);
    await userEvent.click(screen.getAllByRole("button", { name: "Видалити" })[0]);

    expect(requests[0]).toContain('"day_of_week":0');
    expect(requests).toContain(
      'PUT {"day_of_week":2,"time":"07:30:00","channel":"EMAIL","active":false}',
    );
    expect(requests).toContain("DELETE");
  });
});

describe("notification bell", () => {
  it("shows the unread counter and marks all as read", async () => {
    loginAs();
    let unread = 2;
    mockApi({
      "GET /me": ME,
      "GET /stats/me": () => new Response("{}", { status: 500 }),
      "GET /programs": [],
      "GET /achievements": [],
      "GET /notifications": () => ({
        items: [
          {
            id: 1,
            message: "Нове досягнення!",
            is_read: unread === 0,
            created_at: "2026-12-01T09:00:00",
          },
        ],
        total: 1,
        unread,
      }),
      "PATCH /notifications/read-all": () => {
        unread = 0;
        return { updated: 2 };
      },
    });
    renderApp(<App />);

    const bell = await screen.findByRole("button", { name: "Сповіщення, непрочитаних: 2" });
    await userEvent.click(bell);
    expect(await screen.findByText("Нове досягнення!")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Прочитати всі" }));

    expect(
      await screen.findByRole("button", { name: "Сповіщення, непрочитаних: 0" }),
    ).toBeInTheDocument();
  });
});
