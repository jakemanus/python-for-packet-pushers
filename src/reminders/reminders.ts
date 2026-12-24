// A daily notification on this device, at a time the learner picks, if the day's goal isn't met yet.

export type ReminderState =
  | { status: 'unsupported' } // this browser has no push notifications
  | { status: 'blocked' } // the learner told the browser to never allow them here
  | { status: 'off' }
  | { status: 'on'; at: string } // 'HH:MM', local time

export type SavedReminder = { at: string; time_zone: string }

export interface Reminders {
  /** Reads the current state, and repairs a reminder the browser dropped or that was set in another time zone. */
  state(): Promise<ReminderState>
  /** Turn on, or move to another time. Asks the browser for permission; still 'off' if the learner closed the question. */
  turnOn(at: string): Promise<ReminderState>
  turnOff(): Promise<ReminderState>
  /** Every reminder the server has for this learner, on any device: for their data export. */
  saved(): Promise<SavedReminder[]>
}
