from telegram import Update, ReplyKeyboardRemove
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    CommandHandler,
    filters,
)
from dikdurbot.constants import (
    EMAIL_REGEX,
    ASK_EMAIL_TEXT,
    INVALID_EMAIL_TEXT,
    REGISTER_SUCCESS_TEXT,
    REGISTER_CANCELLED_TEXT,
)
from dikdurbot.storage.userbase import add_user

EMAIL = range(1)

async def register_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(ASK_EMAIL_TEXT)
    return EMAIL

async def email_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_email = (update.message.text or "").strip()
    if not EMAIL_REGEX.match(user_email):
        await update.message.reply_text(INVALID_EMAIL_TEXT)
        return EMAIL

    context.user_data["email"] = user_email

    user = update.effective_user
    add_user(
        chat_id=update.effective_chat.id,
        email=user_email,
        username=user.username,
        first_name=user.first_name,
    )

    await update.message.reply_text(
        REGISTER_SUCCESS_TEXT,
        reply_markup=ReplyKeyboardRemove(),
    )
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(REGISTER_CANCELLED_TEXT, reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

def conversation_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler("register", register_command)],
        states={EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, email_received)]},
        fallbacks=[CommandHandler("cancel", cancel)],
    )
