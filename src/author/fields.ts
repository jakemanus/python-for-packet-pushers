// What each step type asks its author for. The keys are what content/pfpp/authoring.py reads.
import type { StepType } from './drafts'

export type Field = {
  key: string
  label: string
  help?: string
  /** text: words. code: Python. line: one short line. The rest repeat: words, code, or code with a reason. */
  kind: 'text' | 'code' | 'line' | 'texts' | 'codes' | 'variants'
  /** repeating fields: what one entry is called */
  item?: string
}

const FORMATTING = 'Leave an empty line between paragraphs. Start a line with "- " for a list. Use `backticks` for code and **stars** for bold.'

const prompt = (help: string): Field => ({ key: 'prompt', label: 'Question', kind: 'text', help })
const setup: Field = {
  key: 'setup', label: 'Starting code (optional)', kind: 'code',
  help: 'Runs before the question, and is always shown with it. Put the values the question uses here.',
}
const note: Field = {
  key: 'note', label: 'Good to know (optional)', kind: 'text',
  help: `Assume no knowledge: explain every Python rule needed to answer, without giving the answer away. ${FORMATTING}`,
}

export const STEP_TYPES: Record<StepType, { name: string; about: string; fields: Field[] }> = {
  explain: {
    name: 'Explain', about: 'Teach one idea, with an example',
    fields: [
      { key: 'text', label: 'Explanation', kind: 'text', help: FORMATTING },
      { key: 'example', label: 'Example (optional)', kind: 'code', help: 'What it prints is added for you.' },
    ],
  },
  predict: {
    name: 'Predict', about: 'Read code and pick what it prints',
    fields: [
      prompt('For example: What does this print?'),
      setup,
      { key: 'code', label: 'Code', kind: 'code', help: 'It has to print something. The right answer is worked out for you.' },
      { key: 'wrong', label: 'Wrong answers', kind: 'texts', item: 'wrong answer' },
      note,
    ],
  },
  tap_fill: {
    name: 'Fill the blanks', about: 'Tap the missing pieces into place',
    fields: [
      prompt('Say exactly what the finished code should do or print.'),
      setup,
      { key: 'code', label: 'Finished code', kind: 'code', help: 'Put << >> around each piece to leave out, like print(<<vlan>>).' },
      { key: 'extra', label: 'Extra wrong pieces', kind: 'texts', item: 'wrong piece' },
      note,
    ],
  },
  reorder: {
    name: 'Reorder', about: 'Put lines of code in order',
    fields: [
      prompt('Say exactly what the program should print.'),
      setup,
      { key: 'lines', label: 'Lines, in the right order', kind: 'code', help: 'They are shuffled for the learner. The code has to print something.' },
      note,
    ],
  },
  spot_bug: {
    name: 'Spot the bug', about: 'Find the broken line',
    fields: [
      prompt('Say what the code should do, and what goes wrong instead.'),
      setup,
      { key: 'code', label: 'Code with the bug', kind: 'code' },
      { key: 'bug_line', label: 'Line number of the bug', kind: 'line', help: 'The first line is 1.' },
      { key: 'fixed_line', label: 'That line, fixed', kind: 'code', help: 'Include any spaces at its start.' },
      { key: 'explanation', label: 'What was wrong', kind: 'text' },
      note,
    ],
  },
  another_way: {
    name: 'Another way', about: 'Compare different ways to write it',
    fields: [
      prompt('For example: Which of these leave the same text in msg?'),
      setup,
      { key: 'reference', label: 'Code to compare with', kind: 'code' },
      { key: 'target', label: 'Variable they should all set', kind: 'line', help: 'For example: msg' },
      { key: 'variants', label: 'Other versions', kind: 'variants', item: 'version', help: 'Whether each one matches is worked out for you.' },
      { key: 'when_to_use', label: 'When to use which (optional)', kind: 'text' },
      note,
    ],
  },
  code: {
    name: 'Code', about: 'Write real Python, checked by running it',
    fields: [
      prompt(`Say exactly what to write, with variable names and the result wanted. ${FORMATTING}`),
      setup,
      { key: 'starter', label: 'Code to start from (optional)', kind: 'code' },
      { key: 'solution', label: 'Solution', kind: 'code' },
      { key: 'variables', label: 'Variables to check', kind: 'line', help: 'Separate them with commas. Each has to end up the same as in your solution.' },
      { key: 'checks', label: 'Your own checks (optional)', kind: 'code', help: 'For functions, say: check("two links", count(links), 2). That is a name, what the code gives, and what it should give.' },
      { key: 'hints', label: 'Hints (up to 3)', kind: 'texts', item: 'hint' },
      { key: 'alternatives', label: 'Other right answers (optional)', kind: 'codes', item: 'right answer', help: 'Shown after passing.' },
      note,
    ],
  },
}
