import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { App } from "../../App";
import type { Exercise } from "../../api/types";
import { REPORT, WORKOUT } from "../../test/fixtures";
import { errorResponse, loginAs, mockApi, renderApp, TEST_USER } from "../../test/utils";

const ADMIN = { ...TEST_USER, role: "ADMIN" as const };
const BASE = { "GET /me": ADMIN, "GET /notifications": { items: [], total: 0, unread: 0 } };
const SQUAT: Exercise = {
  id: 4,
  name: "Присідання",
  muscle_group: "Ноги",
  workout_type: "STRENGTH",
  met_value: 5,
  description: "",
};

function parse(init: RequestInit): Record<string, unknown> {
  return JSON.parse(String(init.body)) as Record<string, unknown>;
}

describe("admin workout editor", () => {
  it("builds a strength workout with a nested block and sends sets × reps only", async () => {
    loginAs(ADMIN);
    let body: Record<string, unknown> = {};
    mockApi({
      ...BASE,
      "GET /exercises": (url: URL) => (url.searchParams.get("type") === "STRENGTH" ? [SQUAT] : []),
      "GET /admin/workouts": [],
      "POST /admin/workouts": (_url: URL, init: RequestInit) => {
        body = parse(init);
        return { ...WORKOUT, id: 20 };
      },
    });
    renderApp(<App />, { route: "/admin/workouts/new" });

    await userEvent.type(await screen.findByLabelText("Назва"), "Ноги");
    await userEvent.selectOptions(screen.getByLabelText(/^Тип/), "STRENGTH");
    await userEvent.click(screen.getByRole("button", { name: "Прибрати вправу" }));
    await userEvent.click(screen.getByRole("button", { name: "+ Блок" }));
    const block = screen.getByRole("group");
    await screen.findByRole("option", { name: "Присідання" });
    await userEvent.selectOptions(within(block).getByLabelText("Вправа"), "4");
    await userEvent.clear(within(block).getByLabelText("Кола"));
    await userEvent.type(within(block).getByLabelText("Кола"), "3");
    await userEvent.click(screen.getByRole("button", { name: "Зберегти тренування" }));

    await screen.findByRole("heading", { name: "Тренування" });
    expect(body).toMatchObject({ name: "Ноги", type: "STRENGTH", difficulty: "BEGINNER" });
    expect(body.items).toEqual([
      {
        kind: "BLOCK",
        name: "Блок",
        rounds: 3,
        children: [{ kind: "EXERCISE", exercise_id: 4, sets: 3, reps: 10, children: [] }],
      },
    ]);
  });

  it("loads an existing workout tree for editing", async () => {
    loginAs(ADMIN);
    mockApi({ ...BASE, "GET /workouts/7": WORKOUT, "GET /exercises": [] });
    renderApp(<App />, { route: "/admin/workouts/7" });

    expect(await screen.findByDisplayValue("Кардіо-старт")).toBeInTheDocument();
    expect(screen.getByDisplayValue("Розминка")).toBeInTheDocument();
    expect(screen.getByLabelText("Хвилин")).toHaveValue(5);
  });
});

describe("admin catalog pages", () => {
  it("creates an exercise and shows a 409 error on delete", async () => {
    loginAs(ADMIN);
    let exercises: Exercise[] = [SQUAT];
    mockApi({
      ...BASE,
      "GET /exercises": () => exercises,
      "POST /admin/exercises": (_url: URL, init: RequestInit) => {
        const created = { ...(parse(init) as Omit<Exercise, "id">), id: 9 };
        exercises = [...exercises, created];
        return created;
      },
      "DELETE /admin/exercises/4": () => errorResponse(409, "Вправа використовується"),
    });
    renderApp(<App />, { route: "/admin/exercises" });

    await screen.findByRole("cell", { name: "Присідання" });
    await userEvent.type(screen.getByLabelText("Назва"), "Біг");
    await userEvent.type(screen.getByLabelText("Група м'язів"), "Ноги");
    await userEvent.click(screen.getByRole("button", { name: "Додати" }));
    expect(await screen.findByRole("cell", { name: "Біг" })).toBeInTheDocument();

    await userEvent.click(screen.getAllByRole("button", { name: "Видалити" })[0]);
    expect(await screen.findByRole("alert")).toHaveTextContent("Вправа використовується");
  });

  it("changes another user's role but not my own", async () => {
    loginAs(ADMIN);
    let patched: unknown;
    const other = { ...TEST_USER, id: 2, display_name: "Петро", email: "p@example.com" };
    mockApi({
      ...BASE,
      "GET /admin/users": { items: [ADMIN, other], total: 2 },
      "PATCH /admin/users/2/role": (_url: URL, init: RequestInit) => {
        patched = parse(init);
        return { ...other, role: "ADMIN" };
      },
    });
    renderApp(<App />, { route: "/admin/users" });

    expect(await screen.findByLabelText("Роль Олена")).toBeDisabled();
    await userEvent.selectOptions(screen.getByLabelText("Роль Петро"), "ADMIN");

    await waitFor(() => expect(patched).toEqual({ role: "ADMIN" }));
  });

  it("switches between the R2 and R3 reports", async () => {
    loginAs(ADMIN);
    const fetchSpy = mockApi({
      ...BASE,
      "GET /reports/popular-workouts": { ...REPORT, title: "Популярні тренування" },
      "GET /reports/average-activity": { ...REPORT, title: "Середня активність" },
    });
    renderApp(<App />, { route: "/admin/reports" });

    expect(await screen.findByRole("heading", { name: "Популярні тренування" })).toBeVisible();
    await userEvent.click(screen.getByRole("button", { name: /R3/ }));

    expect(await screen.findByRole("heading", { name: "Середня активність" })).toBeVisible();
    const urls = fetchSpy.mock.calls.map(([url]) => String(url));
    expect(urls.some((url) => url.startsWith("/api/reports/average-activity?from="))).toBe(true);
  });
});
