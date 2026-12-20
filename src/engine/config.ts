// Every tunable number in the game lives here (spec S3). Jake will tune these after a week of use.
export const XP = {
  tapStep: 5,
  codeStep: 10,
  lessonBonus: 10, // first completion only
  lab: 50,
  incident: 25,
  reviewSession: 15,
  firstTryMultiplier: 1.5, // rounded up
  shownAnswerShare: 0.5, // retyping a shown answer, rounded down
} as const

/** Daily goals in XP (spec S6). A floor, never a cap. */
export const GOALS = { casual: 20, regular: 40, serious: 80 } as const
export const STREAK = {
  defaultGoal: GOALS.regular,
  maxFreezes: 2,
  weekLength: 7, // goal days in a row that earn a freeze
  bigDayMultiple: 3, // a day at 3x goal earns a freeze
  repairMultiple: 2, // 2x goal the day after a break restores the streak, once a calendar month
} as const
