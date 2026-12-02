import { describe, expect, it } from "vitest";

import { translateDetail, translateIssue } from "./errorMessages";

describe("translateDetail", () => {
  it("translates known backend messages", () => {
    expect(translateDetail("Invalid email or password")).toBe("Невірний email або пароль");
    expect(translateDetail("Workout 7 not found")).toBe("Тренування не знайдено");
    expect(translateDetail("Exercise 'Біг' is CARDIO, but the workout is YOGA")).toBe(
      "Вправа «Біг» має тип «кардіо», а тренування — «йога»",
    );
  });

  it("keeps unknown messages as they are", () => {
    expect(translateDetail("Something odd")).toBe("Something odd");
  });
});

describe("translateIssue", () => {
  it("names the field in Ukrainian and translates the message", () => {
    expect(translateIssue(["body", "email"], "value is not a valid email address: x")).toBe(
      "Email: некоректна адреса email",
    );
    expect(
      translateIssue(["body", "birth_date"], "Value error, age must be between 12 and 100 years"),
    ).toBe("Дата народження: Вік має бути від 12 до 100 років");
  });

  it("uses the last named part of a nested location", () => {
    expect(
      translateIssue(["body", "items", 0, "rounds"], "Input should be greater than or equal to 1"),
    ).toBe("Кола: має бути не менше 1");
  });
});
