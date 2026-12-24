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
  weeklyGoalDays: 5, // the weekly goal is this many daily goals, so a week has two days of slack
} as const

/** Ranks in order (spec S3). Each needs XP, a finished unit and labs, plus the rank before it. */
export const RANKS = [
  { name: 'NOC Tech', xp: 0, unit: null, labs: 0 },
  { name: 'Network Engineer', xp: 500, unit: 'access', labs: 0 },
  { name: 'Senior Network Engineer', xp: 1500, unit: 'distribution', labs: 0 },
  { name: 'Automation Engineer', xp: 3500, unit: 'core', labs: 4 },
] as const

/** Spaced review (spec S5): Leitner boxes 1-5; right moves up, wrong resets to box 1, past box 5 is mastered. */
export const REVIEW = {
  intervals: [1, 3, 7, 14, 30], // days until a card in box 1..5 is due again
  sessionSize: 10,
  newDrillsPerDay: 1,
  rewriteBoxes: [2, 4], // in these boxes an old code answer is asked as "write it another way", if it has a rewrite
} as const

/** Test-out quizzes (spec 20d): the share of questions to get right, first try and without help. */
export const QUIZ = { passShare: 0.8 } as const
