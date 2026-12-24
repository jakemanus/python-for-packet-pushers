-- Runs on a local stack only: its schedule must call its own function, not the real project's.
update private.reminder_config set function_url = 'http://kong:8000/functions/v1/streak-reminders';
