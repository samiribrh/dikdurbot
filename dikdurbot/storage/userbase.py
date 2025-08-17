from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict, Optional
import logging

logger = logging.getLogger(__name__)

# Persist userbase in logs/ so it stays out of git and near logs
USERBASE_FILE = Path(__file__).resolve().parent.parent.parent / "logs" / "userbase.json"


def _load() -> Dict[str, Any]:
    if not USERBASE_FILE.exists():
        return {}
    try:
        with USERBASE_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.error("Failed to load userbase.json: %s", e)
        return {}


def _save(data: Dict[str, Any]) -> None:
    try:
        USERBASE_FILE.parent.mkdir(exist_ok=True)
        with USERBASE_FILE.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error("Failed to save userbase.json: %s", e)


def add_user(chat_id: int, email: str, username: Optional[str] = None, first_name: Optional[str] = None) -> None:
    data = _load()
    existing = data.get(str(chat_id)) or {}
    data[str(chat_id)] = {
        "chat_id": chat_id,
        "email": email,
        "username": username,
        "first_name": first_name,
        # keep any existing fields (reminder_text, interval_minutes, reminders_enabled, etc.)
        **{k: v for k, v in existing.items() if k not in {"chat_id", "email", "username", "first_name"}},
    }
    _save(data)
    logger.info("Added/updated user in userbase: chat_id=%s email=%s", chat_id, email)


def all_users() -> Dict[str, Any]:
    return _load()


def get_user(chat_id: int) -> Optional[Dict[str, Any]]:
    return _load().get(str(chat_id))


def is_registered(chat_id: int) -> bool:
    u = get_user(chat_id)
    return bool(u and u.get("email"))


# --- Custom reminder text helpers ---

def set_reminder_text(chat_id: int, text: str) -> None:
    data = _load()
    user = data.get(str(chat_id))
    if not user:
        return
    user["reminder_text"] = text
    data[str(chat_id)] = user
    _save(data)
    logger.info("Updated reminder text for chat_id=%s", chat_id)


def get_reminder_text(chat_id: int) -> Optional[str]:
    data = _load()
    user = data.get(str(chat_id))
    if not user:
        return None
    return user.get("reminder_text")


def reset_reminder_text(chat_id: int) -> None:
    data = _load()
    user = data.get(str(chat_id))
    if not user:
        return
    if "reminder_text" in user:
        user.pop("reminder_text")
    data[str(chat_id)] = user
    _save(data)
    logger.info("Reset reminder text to default for chat_id=%s", chat_id)


# --- Interval preference helpers ---

def set_interval_pref(chat_id: int, minutes: int) -> None:
    data = _load()
    user = data.get(str(chat_id))
    if not user:
        return
    user["interval_minutes"] = int(minutes)
    data[str(chat_id)] = user
    _save(data)
    logger.info("Updated interval preference for chat_id=%s: %s minute(s)", chat_id, minutes)


def get_interval_pref(chat_id: int) -> Optional[int]:
    data = _load()
    user = data.get(str(chat_id))
    if not user:
        return None
    val = user.get("interval_minutes")
    try:
        return int(val) if val is not None else None
    except Exception:
        return None


# --- Reminders running/stopped state ---

def set_reminders_enabled(chat_id: int, enabled: bool) -> None:
    data = _load()
    user = data.get(str(chat_id))
    if not user:
        return
    user["reminders_enabled"] = bool(enabled)
    data[str(chat_id)] = user
    _save(data)
    logger.info("Set reminders_enabled for chat_id=%s to %s", chat_id, enabled)


def get_reminders_enabled(chat_id: int) -> bool:
    data = _load()
    user = data.get(str(chat_id))
    if not user:
        return False
    return bool(user.get("reminders_enabled", False))
