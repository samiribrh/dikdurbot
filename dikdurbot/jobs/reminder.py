from __future__ import annotations
from datetime import timedelta
from typing import Dict

from telegram.ext import ContextTypes, Application
from dikdurbot.constants import REMINDER_TEXT
from dikdurbot.config import Config
from dikdurbot.storage.userbase import (
    get_reminder_text,
    get_interval_pref,
    all_users,
    get_reminders_enabled,
)

# Minimal, explicit state (per-chat interval in minutes)
intervals_min: Dict[int, int] = {}


def _job_name(chat_id: int) -> str:
    return f"reminder_{chat_id}"


async def reminder_job(ctx: ContextTypes.DEFAULT_TYPE):
    chat_id = ctx.job.chat_id
    text = get_reminder_text(chat_id) or REMINDER_TEXT
    await ctx.bot.send_message(chat_id=chat_id, text=text)


def _normalize_minutes(m) -> int:
    try:
        return int(str(m).strip())
    except Exception:
        return Config.from_env().default_interval_min


def _effective_minutes(chat_id: int) -> int:
    """
    Resolve the interval for a chat:
    1) user-specific saved preference (userbase)
    2) in-memory current setting (intervals_min)
    3) global default from config
    """
    saved = get_interval_pref(chat_id)
    if saved is not None:
        return _normalize_minutes(saved)
    if chat_id in intervals_min:
        return _normalize_minutes(intervals_min[chat_id])
    return Config.from_env().default_interval_min


def cancel_job(application: Application, chat_id: int) -> None:
    jq = application.job_queue
    if jq is None:
        return
    for job in jq.get_jobs_by_name(_job_name(chat_id)):
        job.schedule_removal()


def _schedule(application: Application, chat_id: int, minutes: int) -> None:
    jq = application.job_queue
    if jq is None:
        return
    # remove existing
    for job in jq.get_jobs_by_name(_job_name(chat_id)):
        job.schedule_removal()
    # schedule new
    jq.run_repeating(
        reminder_job,
        interval=timedelta(minutes=minutes),
        first=timedelta(seconds=0),
        name=_job_name(chat_id),
        chat_id=chat_id,
    )


async def start_or_update_job(context: ContextTypes.DEFAULT_TYPE, chat_id: int) -> None:
    minutes = _effective_minutes(chat_id)
    intervals_min[chat_id] = minutes  # reflect the latest choice in memory
    _schedule(context.application, chat_id, minutes)


def resume_all_jobs(application: Application) -> None:
    """
    Called at startup to restore running reminders for all users who had them enabled.
    """
    users = all_users()
    if not users:
        return
    for key, user in users.items():
        try:
            chat_id = int(user.get("chat_id"))
        except Exception:
            continue
        if not get_reminders_enabled(chat_id):
            continue
        minutes = _effective_minutes(chat_id)
        intervals_min[chat_id] = minutes
        _schedule(application, chat_id, minutes)
