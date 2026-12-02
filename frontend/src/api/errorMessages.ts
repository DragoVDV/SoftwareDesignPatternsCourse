/** Translates backend error texts (English, part of the API contract) into Ukrainian for the UI. */

const TYPE_NAMES: Record<string, string> = {
  CARDIO: "кардіо",
  STRENGTH: "силове",
  YOGA: "йога",
};

const ENTITY_NAMES: Record<string, string> = {
  Achievement: "Досягнення",
  Challenge: "Челендж",
  Exercise: "Вправу",
  Notification: "Сповіщення",
  Program: "Програму",
  Reminder: "Нагадування",
  User: "Користувача",
  Workout: "Тренування",
};

const typeName = (value: string) => TYPE_NAMES[value] ?? value;

type Rule = [RegExp, (...groups: string[]) => string];

const DETAIL_RULES: Rule[] = [
  [/^Invalid email or password$/, () => "Невірний email або пароль"],
  [/^Email (.+) is already registered$/, (email) => `Email ${email} уже зареєстровано`],
  [/^Not authenticated$|^Invalid or expired token$/, () => "Сесія завершилась, увійдіть знову"],
  [/^User no longer exists$/, () => "Користувача більше не існує"],
  [/^Admin role required$/, () => "Потрібні права адміністратора"],
  [/^(\w+) (\S+) not found$/, (entity) => `${ENTITY_NAMES[entity] ?? entity} не знайдено`],
  [/^Exercise '(.+)' already exists$/, (name) => `Вправа «${name}» уже існує`],
  [
    /^Exercise is used in workouts and cannot be deleted$/,
    () => "Вправа використовується в тренуваннях, тому її не можна видалити",
  ],
  [
    /^Cannot change the type of an exercise used in workouts$/,
    () => "Не можна змінити тип вправи, яка використовується в тренуваннях",
  ],
  [
    /^Workout has completed sessions and cannot be deleted$/,
    () => "Тренування вже виконували, тому його не можна видалити",
  ],
  [
    /^Exercise '(.+)' is (\w+), but the workout is (\w+)$/,
    (name, actual, expected) =>
      `Вправа «${name}» має тип «${typeName(actual)}», а тренування — «${typeName(expected)}»`,
  ],
  [
    /^Exercise '(.+)' needs positive sets and reps$/,
    (name) => `Для вправи «${name}» вкажіть додатні підходи й повтори`,
  ],
  [
    /^Exercise '(.+)' needs a positive duration_min$/,
    (name) => `Для вправи «${name}» вкажіть додатну тривалість`,
  ],
  [/^Block '(.+)' must have at least 1 round$/, (name) => `Блок «${name}» має мати хоча б 1 коло`],
  [
    /^Block '(.+)' must contain at least one exercise$|^a BLOCK needs at least one child$/,
    (name) => (name ? `Блок «${name}» має містити хоча б одну вправу` : "Блок порожній"),
  ],
  [/^Exercises not found/, () => "Деякі вправи не знайдено"],
  [/^Workouts not found/, () => "Деякі тренування не знайдено"],
  [/^Achievement code '(.+)' already exists$/, (code) => `Досягнення з кодом «${code}» уже існує`],
  [
    /^An admin cannot remove the ADMIN role from themselves$/,
    () => "Не можна зняти роль адміністратора із себе",
  ],
  [/^Period must not be longer than 1 year$/, () => "Період не може перевищувати 1 рік"],
  [/^'from' must not be later than 'to'$/, () => "Дата «з» не може бути пізніше дати «по»"],
  [
    /^end_date must not be earlier than start_date$/,
    () => "Дата завершення не може бути раніше дати початку",
  ],
  [/^completed_at cannot be in the future$/, () => "Дата тренування не може бути в майбутньому"],
  [
    /^age must be between (\d+) and (\d+) years$/,
    (min, max) => `Вік має бути від ${min} до ${max} років`,
  ],
  [/^Program name is required$/, () => "Вкажіть назву програми"],
  [/^Program must contain at least one workout day$/, () => "Додайте хоча б один день тренувань"],
  [
    /^Program must last (\d+)-(\d+) weeks$/,
    (min, max) => `Програма триває від ${min} до ${max} тижнів`,
  ],
  [
    /^Week (\d+), day (\d+) already has a workout$/,
    (week) => `У тижні ${week} цей день уже зайнятий`,
  ],
  [/^Week (\d+) is outside the program$/, (week) => `Тиждень ${week} поза межами програми`],
  [
    /^The library has no (\w+) workouts yet$/,
    (type) => `У бібліотеці ще немає тренувань типу «${typeName(type)}»`,
  ],
];

/** Pydantic messages (`msg` of a 422 issue). */
const VALIDATION_RULES: Rule[] = [
  [/^Field required$/, () => "обов'язкове поле"],
  [/^value is not a valid email address/, () => "некоректна адреса email"],
  [/^String should have at least (\d+) characters?$/, (n) => `щонайменше ${n} символ(ів)`],
  [/^String should have at most (\d+) characters?$/, (n) => `не більше ${n} символів`],
  [/^Input should be greater than or equal to (\S+)$/, (n) => `має бути не менше ${n}`],
  [/^Input should be greater than (\S+)$/, (n) => `має бути більше ${n}`],
  [/^Input should be less than or equal to (\S+)$/, (n) => `має бути не більше ${n}`],
  [/^Input should be less than (\S+)$/, (n) => `має бути менше ${n}`],
  [/^Input should be a valid (number|integer)/, () => "має бути числом"],
  [/^Input should be a valid date/, () => "некоректна дата"],
  [/^Value error, (.+)$/, (message) => translateDetail(message)],
];

const FIELD_NAMES: Record<string, string> = {
  email: "Email",
  password: "Пароль",
  display_name: "Ім'я",
  birth_date: "Дата народження",
  height_cm: "Зріст",
  weight_kg: "Вага",
  name: "Назва",
  title: "Назва",
  code: "Код",
  description: "Опис",
  met_value: "MET",
  muscle_group: "Група м'язів",
  threshold: "Поріг",
  target_value: "Ціль",
  start_date: "Початок",
  end_date: "Кінець",
  weeks: "Тривалість",
  rounds: "Кола",
  sets: "Підходи",
  reps: "Повтори",
  duration_min: "Хвилини",
  time: "Час",
};

function applyRules(rules: Rule[], message: string): string | null {
  for (const [pattern, render] of rules) {
    const match = pattern.exec(message);
    if (match) return render(...match.slice(1).map((group) => group ?? ""));
  }
  return null;
}

export function translateDetail(message: string): string {
  return applyRules(DETAIL_RULES, message) ?? message;
}

export function translateIssue(loc: (string | number)[], message: string): string {
  const text = applyRules(VALIDATION_RULES, message) ?? message;
  const field = [...loc].reverse().find((part): part is string => typeof part === "string");
  if (!field || field === "body") return text;
  return `${FIELD_NAMES[field] ?? field}: ${text}`;
}
