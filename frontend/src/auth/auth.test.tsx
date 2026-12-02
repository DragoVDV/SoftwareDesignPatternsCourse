import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { App } from "../App";
import { errorResponse, loginAs, mockApi, renderApp, TEST_USER } from "../test/utils";

describe("authentication flow", () => {
  it("redirects anonymous users to the login page", async () => {
    renderApp(<App />, { route: "/library" });

    expect(await screen.findByRole("heading", { name: "Вхід у FitApp" })).toBeInTheDocument();
  });

  it("logs in, stores the token and shows the dashboard", async () => {
    mockApi({ "POST /auth/login": { access_token: "jwt" }, "GET /me": TEST_USER });
    renderApp(<App />, { route: "/login" });

    await userEvent.type(screen.getByLabelText("Email"), "user@example.com");
    await userEvent.type(screen.getByLabelText("Пароль"), "secret123");
    await userEvent.click(screen.getByRole("button", { name: "Увійти" }));

    expect(await screen.findByRole("heading", { name: /Вітаємо, Олена/ })).toBeInTheDocument();
    expect(localStorage.getItem("fitapp.token")).toBe("jwt");
  });

  it("shows the server error on wrong credentials", async () => {
    mockApi({ "POST /auth/login": () => errorResponse(401, "Невірний email або пароль") });
    renderApp(<App />, { route: "/login" });

    await userEvent.type(screen.getByLabelText("Email"), "user@example.com");
    await userEvent.type(screen.getByLabelText("Пароль"), "wrong-pass");
    await userEvent.click(screen.getByRole("button", { name: "Увійти" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Невірний email або пароль");
  });

  it("validates the password length before registering", async () => {
    const fetchSpy = mockApi({});
    renderApp(<App />, { route: "/register" });

    await userEvent.type(screen.getByLabelText("Ім'я"), "Олена");
    await userEvent.type(screen.getByLabelText("Email"), "user@example.com");
    await userEvent.type(screen.getByLabelText("Пароль"), "short");
    await userEvent.click(screen.getByRole("button", { name: "Зареєструватися" }));

    expect(screen.getByRole("alert")).toHaveTextContent("щонайменше 8 символів");
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("validates the name and email before registering", async () => {
    const fetchSpy = mockApi({});
    renderApp(<App />, { route: "/register" });

    await userEvent.type(screen.getByLabelText("Email"), "not-an-email");
    await userEvent.type(screen.getByLabelText("Пароль"), "secret123");
    await userEvent.click(screen.getByRole("button", { name: "Зареєструватися" }));
    expect(screen.getByRole("alert")).toHaveTextContent("Вкажіть ім'я");

    await userEvent.type(screen.getByLabelText("Ім'я"), "Олена");
    await userEvent.click(screen.getByRole("button", { name: "Зареєструватися" }));
    expect(screen.getByRole("alert")).toHaveTextContent("коректну адресу email");
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("opens the profile page after a successful registration", async () => {
    mockApi({
      "POST /auth/register": TEST_USER,
      "POST /auth/login": { access_token: "jwt" },
      "GET /me": { ...TEST_USER, profile: null },
      "GET /me/weight": [],
      "GET /notifications": { items: [], total: 0, unread: 0 },
    });
    renderApp(<App />, { route: "/register" });

    await userEvent.type(screen.getByLabelText("Ім'я"), "Олена");
    await userEvent.type(screen.getByLabelText("Email"), "user@example.com");
    await userEvent.type(screen.getByLabelText("Пароль"), "secret123");
    await userEvent.click(screen.getByRole("button", { name: "Зареєструватися" }));

    expect(await screen.findByRole("heading", { name: "Дані профілю" })).toBeInTheDocument();
  });

  it("logs out and returns to the login page", async () => {
    mockApi({ "GET /me": loginAs() });
    renderApp(<App />);

    await userEvent.click(await screen.findByRole("button", { name: "Вийти" }));

    expect(await screen.findByRole("heading", { name: "Вхід у FitApp" })).toBeInTheDocument();
    expect(localStorage.getItem("fitapp.token")).toBeNull();
  });
});

describe("role-based routes", () => {
  it("shows 403 to a regular user opening an admin page", async () => {
    mockApi({ "GET /me": loginAs() });
    renderApp(<App />, { route: "/admin/users" });

    expect(await screen.findByRole("heading", { name: "403" })).toBeInTheDocument();
    expect(screen.queryByText("Адміністрування")).not.toBeInTheDocument();
  });

  it("shows the admin navigation to administrators", async () => {
    mockApi({ "GET /me": loginAs({ ...TEST_USER, role: "ADMIN" }) });
    renderApp(<App />);

    expect(await screen.findByText("Адміністрування")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Користувачі" })).toHaveAttribute(
      "href",
      "/admin/users",
    );
  });

  it("drops an expired token and asks to log in again", async () => {
    loginAs();
    mockApi({ "GET /me": () => errorResponse(401, "Token expired") });
    renderApp(<App />);

    expect(await screen.findByRole("heading", { name: "Вхід у FitApp" })).toBeInTheDocument();
    expect(localStorage.getItem("fitapp.token")).toBeNull();
  });
});
