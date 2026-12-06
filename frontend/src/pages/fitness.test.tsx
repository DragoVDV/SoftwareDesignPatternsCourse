import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { App } from "../App";
import {
  ACHIEVEMENTS,
  PROFILE,
  programStartingThisWeek,
  REPORT,
  SESSION,
  STATS,
  WORKOUT,
} from "../test/fixtures";
import { errorResponse, loginAs, mockApi, renderApp, TEST_USER } from "../test/utils";

const ME = { ...TEST_USER, profile: PROFILE };
const COMMON = { "GET /me": ME, "GET /notifications": { items: [], total: 0, unread: 0 } };

describe("dashboard", () => {
  it("shows week stats, the next program workout and the latest achievement", async () => {
    loginAs();
    mockApi({
      ...COMMON,
      "GET /stats/me": STATS,
      "GET /programs": [programStartingThisWeek()],
      "GET /programs/5": programStartingThisWeek(),
      "GET /achievements": ACHIEVEMENTS,
    });
    renderApp(<App />);

    expect(await screen.findByText("640,5")).toBeInTheDocument();
    expect(screen.getByText("2 дн.")).toBeInTheDocument();
    expect(await screen.findByRole("heading", { name: "Кардіо-старт" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Почати тренування" })).toHaveAttribute(
      "href",
      "/workouts/7",
    );
    expect(await screen.findByText("Перше тренування")).toBeInTheDocument();
  });

  it("suggests creating a program when there is none", async () => {
    loginAs();
    mockApi({ ...COMMON, "GET /stats/me": STATS, "GET /programs": [], "GET /achievements": [] });
    renderApp(<App />);

    expect(await screen.findByRole("link", { name: /Створіть або згенеруйте/ })).toBeVisible();
  });
});

describe("library and workout", () => {
  it("sends the chosen filters to the API", async () => {
    loginAs();
    const fetchSpy = mockApi({ ...COMMON, "GET /workouts": [WORKOUT] });
    renderApp(<App />, { route: "/workouts" });

    expect(await screen.findByRole("heading", { name: "Кардіо-старт" })).toBeInTheDocument();
    await userEvent.selectOptions(screen.getByLabelText("Тип"), "YOGA");

    const urls = fetchSpy.mock.calls.map(([url]) => String(url));
    expect(urls).toContain("/api/workouts?type=YOGA");
  });

  it("shows the exercise tree and completes the workout", async () => {
    loginAs();
    let sentBody: unknown;
    mockApi({
      ...COMMON,
      "GET /workouts/7": WORKOUT,
      "POST /sessions": (_url: URL, init: RequestInit) => {
        sentBody = JSON.parse(String(init.body));
        return SESSION;
      },
    });
    renderApp(<App />, { route: "/workouts/7" });

    const tree = await screen.findByRole("list", { name: "Структура тренування" });
    expect(within(tree).getByText("Стрибки")).toBeInTheDocument();
    expect(within(tree).getByText("2 кола")).toBeInTheDocument();

    await userEvent.type(screen.getByLabelText("Фактична тривалість, хв"), "35");
    await userEvent.click(screen.getByRole("button", { name: "Завершити тренування" }));

    expect(await screen.findByText("Тренування завершено! 💪")).toBeInTheDocument();
    expect(screen.getByText("291,7 ккал")).toBeInTheDocument();
    expect(sentBody).toEqual({ workout_id: 7, duration_min: 35 });
  });

  it("shows a retry button when loading fails", async () => {
    loginAs();
    mockApi({ ...COMMON, "GET /workouts/99": () => errorResponse(404, "Workout not found") });
    renderApp(<App />, { route: "/workouts/99" });

    expect(await screen.findByRole("alert")).toHaveTextContent("Workout not found");
    expect(screen.getByRole("button", { name: "Спробувати ще" })).toBeInTheDocument();
  });
});

describe("programs", () => {
  it("generates a program and opens its calendar", async () => {
    loginAs();
    const program = programStartingThisWeek();
    mockApi({
      ...COMMON,
      "GET /programs": [],
      "POST /programs/generate": program,
      "GET /programs/5": program,
    });
    renderApp(<App />, { route: "/programs" });

    await userEvent.click(await screen.findByRole("button", { name: "Згенерувати" }));

    expect(await screen.findByRole("heading", { name: "Моя програма" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Силове" })).toHaveAttribute("href", "/workouts/8");
  });
});

describe("progress", () => {
  it("shows stats, the R1 report table and paginated history", async () => {
    loginAs();
    mockApi({
      ...COMMON,
      "GET /stats/me": STATS,
      "GET /reports/progress/me": REPORT,
      "GET /sessions": { items: [SESSION], total: 1 },
    });
    renderApp(<App />, { route: "/progress" });

    expect(await screen.findByText(/^[-−]1,2 кг$/)).toBeInTheDocument();
    expect(await screen.findByRole("columnheader", { name: "Вага, кг" })).toBeInTheDocument();
    expect(await screen.findByRole("cell", { name: "Кардіо-старт" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Старіші →" })).toBeDisabled();
  });
});
