from telegram import Update
from telegram.ext import ContextTypes

from dikdurbot.jobs.reminder import (
    start_or_update_job,
    cancel_job,
    intervals_min,
    _normalize_minutes,
)
from dikdurbot.config import Config
from dikdurbot.storage.userbase import (
    is_registered,
    set_interval_pref,
    get_interval_pref,
    set_reminders_enabled,
)
from dikdurbot.constants import (
    REMINDERS_ENABLED_TEXT,
    REMINDERS_STOPPED_TEXT,
    INTERVAL_UPDATED_TEXT,
    INTERVAL_USAGE_TEXT,
    INTERVAL_INVALID_TEXT,
    NOT_REGISTERED_TEXT,
)

async def start_reminders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_registered(chat_id):
        await update.message.reply_text(NOT_REGISTERED_TEXT)
        return

    # Prefer saved user preference; fall back to config default
    saved = get_interval_pref(chat_id)
    base = saved if saved is not None else Config.from_env().default_interval_min
    intervals_min[chat_id] = _normalize_minutes(base)

    set_reminders_enabled(chat_id, True)
    await start_or_update_job(context, chat_id)
    await update.message.reply_text(
        REMINDERS_ENABLED_TEXT.format(minutes=intervals_min[chat_id])
    )

async def stop_reminders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    set_reminders_enabled(chat_id, False)
    cancel_job(context.application, chat_id)
    await update.message.reply_text(REMINDERS_STOPPED_TEXT)

async def set_interval(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not is_registered(chat_id):
        await update.message.reply_text(NOT_REGISTERED_TEXT)
        return

    if not context.args:
        await update.message.reply_text(INTERVAL_USAGE_TEXT)
        return
    try:
        minutes = int(context.args[0])
    except Exception:
        await update.message.reply_text(INTERVAL_INVALID_TEXT)
        return

    if minutes < 1 or minutes > 1440:
        await update.message.reply_text(INTERVAL_INVALID_TEXT)
        return

    # Persist preference and reflect in memory
    set_interval_pref(chat_id, minutes)
    intervals_min[chat_id] = minutes

    # If reminders are already running (per-state), apply immediately
    # We don't force-enable if the user has them stopped.
    await start_or_update_job(context, chat_id)

    await update.message.reply_text(INTERVAL_UPDATED_TEXT.format(minutes=minutes))
