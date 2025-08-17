from telegram import ReplyKeyboardMarkup

def main_menu() -> ReplyKeyboardMarkup:
    kb = [["/register", "/status"], ["/startreminders", "/stopreminders"]]
    return ReplyKeyboardMarkup(kb, resize_keyboard=True)
