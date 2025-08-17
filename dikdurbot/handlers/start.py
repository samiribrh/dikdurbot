from telegram import Update
from telegram.ext import ContextTypes
from dikdurbot.keyboards import main_menu
from dikdurbot.constants import WELCOME_TEXT

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME_TEXT, reply_markup=main_menu())
