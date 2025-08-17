import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler

from telegram import BotCommand
from telegram.ext import Application, CommandHandler

from dikdurbot.config import Config
from dikdurbot.handlers.start import start_command
from dikdurbot.handlers.register import conversation_handler
from dikdurbot.handlers.reminders import start_reminders, stop_reminders, set_interval
from dikdurbot.handlers.status import status_cmd
from dikdurbot.handlers.errors import on_error
from dikdurbot.handlers.help import help_cmd
from dikdurbot.handlers.reminder_text import set_reminder_text_cmd, reset_reminder_text_cmd
from dikdurbot.jobs.reminder import resume_all_jobs

# --- Logging Configuration ---
LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "dikdurbot.log"

formatter = logging.Formatter(
    "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

file_handler = RotatingFileHandler(
    LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8"
)
file_handler.setFormatter(formatter)
file_handler.setLevel(logging.INFO)

console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(formatter)
console_handler.setLevel(logging.INFO)

logging.basicConfig(level=logging.INFO, handlers=[file_handler, console_handler])
logger = logging.getLogger(__name__)
# --- End Logging Configuration ---


async def _post_init(application: Application) -> None:
    """Register commands and resume active reminders after startup."""
    commands = [
        BotCommand("start", "Show welcome and main menu"),
        BotCommand("register", "Register your email (required before reminders)"),
        BotCommand("startreminders", "Start posture reminders"),
        BotCommand("stopreminders", "Stop posture reminders"),
        BotCommand("interval", "Set reminder interval (e.g. /interval 15)"),
        BotCommand("setremindertext", "Set your custom reminder text"),
        BotCommand("resetremindertext", "Reset reminder text to default"),
        BotCommand("status", "Show reminder status and interval"),
        BotCommand("help", "Show help"),
    ]
    await application.bot.set_my_commands(commands)

    # Restore any reminders that were enabled before the bot was stopped
    resume_all_jobs(application)
    logger.info("Resumed reminder jobs for enabled users (if any).")


def build_app() -> Application:
    cfg = Config.from_env()
    application = (
        Application.builder()
        .token(cfg.api_token)
        .post_init(_post_init)  # ensures the '/' popup list and job resume
        .build()
    )

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(conversation_handler())
    application.add_handler(CommandHandler("startreminders", start_reminders))
    application.add_handler(CommandHandler("stopreminders", stop_reminders))
    application.add_handler(CommandHandler("interval", set_interval))
    application.add_handler(CommandHandler("setremindertext", set_reminder_text_cmd))
    application.add_handler(CommandHandler("resetremindertext", reset_reminder_text_cmd))
    application.add_handler(CommandHandler("status", status_cmd))
    application.add_handler(CommandHandler("help", help_cmd))
    application.add_error_handler(on_error)
    return application


def run() -> None:
    logger.info("Starting dikdurbot…")
    app = build_app()
    app.run_polling(poll_interval=3)
