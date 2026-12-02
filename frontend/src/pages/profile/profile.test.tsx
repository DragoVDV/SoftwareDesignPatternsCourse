import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { App } from "../../App";
import { PROFILE } from "../../test/fixtures";
import { loginAs, mockApi, renderApp, TEST_USER } from "../../test/utils";

const NO_NOTIFICATIONS = { items: [], total: 0, unread: 0 };

describe("profile page", () => {
  it("saves a new profile and then shows BMI", async () => {
    loginAs();
    let profile: typeof PROFILE | null = null;
    let sent: Record<string, unknown> = {};
    mockApi({
      "GET /me": () => ({ ...TEST_USER, profile }),
      "GET /notifications": NO_NOTIFICATIONS,
      "GET /me/weight": [],
      "PUT /me/profile": (_url: URL, init: RequestInit) => {
        sent = JSON.parse(String(init.body)) as Record<string, unknown>;
        profile = PROFILE;
        return PROFILE;
      },
    });
    renderApp(<App />, { route: "/profile" });

    expect(await screen.findByText("Спочатку збережіть профіль.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Записати" })).toBeDisabled();

    await userEvent.type(screen.getByLabelText("Дата народження"), "1996-05-10");
    await userEvent.selectOptions(screen.getByLabelText("Мета"), "ENDURANCE");
    await userEvent.click(screen.getByRole("button", { name: "Зберегти" }));

    expect(await screen.findByText("Норма")).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("Профіль збережено.");
    expect(sent).toMatchObject({ birth_date: "1996-05-10", goal: "ENDURANCE", height_cm: 170 });
  });

  it("records a weight entry", async () => {
    loginAs();
    let posted: unknown;
    let profile = PROFILE;
    mockApi({
      "GET /me": () => ({ ...TEST_USER, profile }),
      "GET /notifications": NO_NOTIFICATIONS,
      "GET /me/weight": [{ id: 1, date: "2026-11-20", weight_kg: 63 }],
      "POST /me/weight": (_url: URL, init: RequestInit) => {
        posted = JSON.parse(String(init.body));
        profile = { ...PROFILE, weight_kg: 61.5 };
        return { id: 2, date: "2026-12-02", weight_kg: 61.5 };
      },
    });
    renderApp(<App />, { route: "/profile" });

    await userEvent.type(await screen.findByLabelText("Поточна вага, кг"), "61.5");
    await userEvent.click(screen.getByRole("button", { name: "Записати" }));

    await waitFor(() => expect(posted).toEqual({ weight_kg: 61.5 }));
    await waitFor(() => expect(screen.getByLabelText("Поточна вага, кг")).toHaveValue(null));
    // The profile form picks up the new weight instead of keeping the old value.
    await waitFor(() => expect(screen.getByLabelText("Вага, кг")).toHaveValue(61.5));
  });
});
