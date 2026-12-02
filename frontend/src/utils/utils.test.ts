import { describe, expect, it } from "vitest";

import { programStartingThisWeek } from "../test/fixtures";
import {
  addDays,
  daysBetween,
  isoDate,
  parseApiDate,
  percent,
  pluralize,
  startOfWeek,
  weekdayIndex,
} from "./format";
import { bmiCategory } from "./labels";
import { currentWeek, expandTemplate, nextProgramDay, programGrid } from "./program";

describe("date helpers", () => {
  it("uses Monday as day 0, like the API", () => {
    const monday = new Date(2026, 10, 30);
    expect(weekdayIndex(monday)).toBe(0);
    expect(weekdayIndex(addDays(monday, 6))).toBe(6);
    expect(isoDate(startOfWeek(new Date(2026, 11, 2)))).toBe("2026-11-30");
  });

  it("treats naive API datetimes as UTC", () => {
    expect(parseApiDate("2026-12-01T08:00:00").toISOString()).toBe("2026-12-01T08:00:00.000Z");
    expect(isoDate(parseApiDate("2026-12-01"))).toBe("2026-12-01");
  });

  it("counts calendar days and caps percent at 100", () => {
    expect(daysBetween(new Date(2026, 11, 1, 23), new Date(2026, 11, 3, 1))).toBe(2);
    expect(percent(640, 1000)).toBe(64);
    expect(percent(5, 1)).toBe(100);
    expect(percent(1, 0)).toBe(0);
  });
});

describe("program schedule", () => {
  it("expands a weekly template into days of every week", () => {
    const days = expandTemplate(2, [7, null, 8, null, null, null, null]);
    expect(days).toEqual([
      { week_number: 1, day_of_week: 0, workout_id: 7 },
      { week_number: 1, day_of_week: 2, workout_id: 8 },
      { week_number: 2, day_of_week: 0, workout_id: 7 },
      { week_number: 2, day_of_week: 2, workout_id: 8 },
    ]);
  });

  it("finds the next workout day and the current week", () => {
    const program = programStartingThisWeek();
    const next = nextProgramDay(program);
    expect(next?.workout.id).toBe(7);
    expect(isoDate(next!.date)).toBe(isoDate(addDays(startOfWeek(new Date()), 7)));
    expect(currentWeek(program)).toBe(1);
  });

  it("returns null once the program is over", () => {
    expect(nextProgramDay(programStartingThisWeek(), addDays(new Date(), 30))).toBeNull();
  });

  it("builds a weeks × 7 calendar grid", () => {
    const grid = programGrid(programStartingThisWeek());
    expect(grid).toHaveLength(2);
    expect(grid[0].every((day) => day === null)).toBe(true);
    expect(grid[1][2]?.workout.name).toBe("Силове");
  });
});

describe("pluralize", () => {
  it("picks the Ukrainian plural form", () => {
    const forms: [string, string, string] = ["коло", "кола", "кіл"];
    expect([1, 2, 5, 11, 12, 21, 22, 25].map((n) => pluralize(n, forms))).toEqual([
      "1 коло",
      "2 кола",
      "5 кіл",
      "11 кіл",
      "12 кіл",
      "21 коло",
      "22 кола",
      "25 кіл",
    ]);
  });
});

describe("bmiCategory", () => {
  it.each([
    [17, "Недостатня вага"],
    [22, "Норма"],
    [27, "Надлишкова вага"],
    [32, "Ожиріння"],
  ])("BMI %d → %s", (bmi, category) => {
    expect(bmiCategory(bmi)).toBe(category);
  });
});
