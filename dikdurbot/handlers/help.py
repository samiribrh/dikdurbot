from telegram import Update
from telegram.ext import ContextTypes

HELP_TEXT = (
    "Here are the available commands:\n\n"
    "/start — Show welcome and main menu\n"
    "/register — Register your email (required before reminders)\n"
    "/startreminders — Start posture reminders\n"
    "/stopreminders — Stop posture reminders\n"
    "/interval <minutes> — Set reminder interval (1–1440)\n"
    "/setremindertext <text> — Set your custom reminder message\n"
    "/resetremindertext — Reset reminder message back to default\n"
    "/status — Show reminder status and interval\n"
    "/help — Show this help\n"
)

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT)
