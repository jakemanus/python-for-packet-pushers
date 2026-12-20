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
