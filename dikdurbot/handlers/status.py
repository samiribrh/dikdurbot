from telegram import Update
from telegram.ext import ContextTypes

from dikdurbot.jobs.reminder import intervals_min, _normalize_minutes, _job_name
from dikdurbot.config import Config
from dikdurbot.constants import STATUS_TEXT
from dikdurbot.storage.userbase import get_interval_pref

async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    # Prefer saved user preference; then in-memory; then config default
    saved = get_interval_pref(chat_id)
    if saved is not None:
        interval = _normalize_minutes(saved)
    elif chat_id in intervals_min:
        interval = _normalize_minutes(intervals_min[chat_id])
    else:
        interval = Config.from_env().default_interval_min

    jq = context.application.job_queue
    running = bool(jq and jq.get_jobs_by_name(_job_name(chat_id)))
    status = "✅ running" if running else "⏹ stopped"

    await update.message.reply_text(
        STATUS_TEXT.format(status=status, interval=interval)
    )
