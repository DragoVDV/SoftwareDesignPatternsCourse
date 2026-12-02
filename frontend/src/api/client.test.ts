import { describe, expect, it, vi } from "vitest";

import { errorResponse, mockApi } from "../test/utils";
import { api, ApiError, buildUrl, onUnauthorized, tokenStorage } from "./client";

describe("buildUrl", () => {
  it("prefixes /api and skips empty query values", () => {
    expect(buildUrl("/workouts", { type: "CARDIO", difficulty: undefined, q: "" })).toBe(
      "/api/workouts?type=CARDIO",
    );
  });
});

describe("api client", () => {
  it("sends the bearer token and parses JSON", async () => {
    tokenStorage.set("abc");
    const fetchSpy = mockApi({ "GET /me": { id: 1 } });

    await expect(api.get("/me")).resolves.toEqual({ id: 1 });
    const init = fetchSpy.mock.calls[0][1] as RequestInit;
    expect((init.headers as Record<string, string>).Authorization).toBe("Bearer abc");
  });

  it("turns error bodies into ApiError with the server message", async () => {
    mockApi({ "POST /auth/login": () => errorResponse(401, "Невірний email або пароль") });

    const error = await api.post("/auth/login", {}).catch((caught: unknown) => caught);
    expect(error).toBeInstanceOf(ApiError);
    expect(error).toMatchObject({ status: 401, message: "Невірний email або пароль" });
  });

  it("formats pydantic validation errors", async () => {
    const body = { detail: [{ loc: ["body", "email"], msg: "invalid email" }] };
    mockApi({ "POST /auth/register": () => new Response(JSON.stringify(body), { status: 422 }) });

    await expect(api.post("/auth/register", {})).rejects.toThrow("email: invalid email");
  });

  it("calls the unauthorized handler when an authenticated request gets 401", async () => {
    tokenStorage.set("expired");
    const handler = vi.fn();
    onUnauthorized(handler);
    mockApi({ "GET /me": () => errorResponse(401, "Token expired") });

    await expect(api.get("/me")).rejects.toThrow("Token expired");
    expect(handler).toHaveBeenCalledOnce();
    onUnauthorized(null);
  });

  it("returns undefined for 204 responses", async () => {
    mockApi({ "DELETE /reminders/1": () => new Response(null, { status: 204 }) });

    await expect(api.delete("/reminders/1")).resolves.toBeUndefined();
  });
});
