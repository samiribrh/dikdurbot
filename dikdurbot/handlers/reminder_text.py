from telegram import Update
from telegram.ext import ContextTypes
from dikdurbot.storage.userbase import (
    is_registered,
    set_reminder_text,
    reset_reminder_text as reset_text_storage,
)
from dikdurbot.constants import (
    NOT_REGISTERED_TEXT,
    SET_REMINDER_TEXT_USAGE,
    REMINDER_TEXT_UPDATED,
    REMINDER_TEXT_RESET,
)

async def set_reminder_text_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if not is_registered(chat_id):
        await update.message.reply_text(NOT_REGISTERED_TEXT)
        return

    if not context.args:
        await update.message.reply_text(SET_REMINDER_TEXT_USAGE)
        return

    new_text = " ".join(context.args).strip()
    if not new_text:
        await update.message.reply_text(SET_REMINDER_TEXT_USAGE)
        return

    set_reminder_text(chat_id, new_text)
    await update.message.reply_text(REMINDER_TEXT_UPDATED.format(text=new_text))


async def reset_reminder_text_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if not is_registered(chat_id):
        await update.message.reply_text(NOT_REGISTERED_TEXT)
        return

    reset_text_storage(chat_id)
    await update.message.reply_text(REMINDER_TEXT_RESET)
