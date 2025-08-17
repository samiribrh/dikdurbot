import re

BOT_USERNAME = "dikdurbot"

# Default reminder if user hasn't customized it
REMINDER_TEXT = "🧍 Don’t forget your posture!"

EMAIL_REGEX = re.compile(
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)

# User-facing texts
WELCOME_TEXT = (
    "👋 Welcome to DikDurBot!\n\n"
    "This bot helps you keep your posture straight by sending reminders.\n"
    "Before using reminders, please register your email with /register.\n\n"
    "Available options are in the menu below or by typing /help."
)

ASK_EMAIL_TEXT = "✉️ Please send me your email address to register."
INVALID_EMAIL_TEXT = "⚠️ That doesn’t look like a valid email. Try again or /cancel."
REGISTER_SUCCESS_TEXT = "✅ Registration complete! You can now start reminders with /startreminders."
REGISTER_CANCELLED_TEXT = "❌ Registration canceled."

REMINDERS_ENABLED_TEXT = (
    "✅ Reminders are now active every {minutes} minute(s).\n"
    "⏱ To change the interval, type /interval <minutes> (e.g. /interval 15)."
)
REMINDERS_STOPPED_TEXT = "🛑 Reminders stopped. Use /startreminders to resume."
INTERVAL_UPDATED_TEXT = "⏱ Interval updated: every {minutes} minute(s)."
INTERVAL_USAGE_TEXT = "Usage: /interval <minutes>  e.g. /interval 15"
INTERVAL_INVALID_TEXT = "⚠️ Please provide a valid number of minutes (1–1440)."

STATUS_TEXT = "ℹ️ Status: {status}\n⏱ Interval: {interval} minute(s)."
NOT_REGISTERED_TEXT = "❗ You need to register first with /register."

# Reminder text customization
SET_REMINDER_TEXT_USAGE = "✏️ Usage: /setremindertext <your custom message>"
REMINDER_TEXT_UPDATED = "✅ Reminder text updated:\n\n“{text}”"
REMINDER_TEXT_RESET = "🔄 Reminder text reset to default."
