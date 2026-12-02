import type { Program, ProgramDay, ProgramInput } from "../api/fitness";
import { addDays, daysBetween, parseApiDate, startOfWeek } from "./format";

export interface ScheduledDay extends ProgramDay {
  date: Date;
}

/** Week 1 of a program is the calendar week it was created in. */
export function programDate(program: Program, day: ProgramDay): Date {
  const firstMonday = startOfWeek(parseApiDate(program.created_at));
  return addDays(firstMonday, (day.week_number - 1) * 7 + day.day_of_week);
}

/** The first program day today or later, or null when the program is over. */
export function nextProgramDay(program: Program, today: Date = new Date()): ScheduledDay | null {
  const upcoming = program.days
    .map((day) => ({ ...day, date: programDate(program, day) }))
    .filter((day) => daysBetween(today, day.date) >= 0)
    .sort((a, b) => a.date.getTime() - b.date.getTime());
  return upcoming[0] ?? null;
}

/** Which program week (1-based) contains the given date; 0 before the start. */
export function currentWeek(program: Program, today: Date = new Date()): number {
  const firstMonday = startOfWeek(parseApiDate(program.created_at));
  const days = daysBetween(firstMonday, today);
  return days < 0 ? 0 : Math.floor(days / 7) + 1;
}

export function isToday(date: Date, today: Date = new Date()): boolean {
  return daysBetween(today, date) === 0;
}

/** Groups program days into a weeks × 7 grid for the calendar view. */
export function programGrid(program: Program): (ProgramDay | null)[][] {
  const grid = Array.from({ length: program.weeks }, () => Array<ProgramDay | null>(7).fill(null));
  program.days.forEach((day) => {
    const week = grid[day.week_number - 1];
    if (week) week[day.day_of_week] = day;
  });
  return grid;
}

/** Expands a weekly template (weekday → workout) into days for every program week. */
export function expandTemplate(weeks: number, template: (number | null)[]): ProgramInput["days"] {
  return Array.from({ length: weeks }, (_, week) =>
    template.flatMap((workoutId, day) =>
      workoutId ? [{ week_number: week + 1, day_of_week: day, workout_id: workoutId }] : [],
    ),
  ).flat();
}
