
import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
IMAGE_URL = os.getenv("START_IMAGE_URL", "")

TOPICS = {
    "reform": ("Великие реформы", "Александр II провёл масштабные преобразования: отмену крепостного права, земскую, судебную, военную и городскую реформы."),
    "serf": ("Отмена крепостного права", "19 февраля 1861 года Александр II подписал манифест об отмене крепостного права. Крестьяне получили личную свободу, но земельный вопрос оставался сложным."),
    "zemstvo": ("Земская реформа", "В 1864 году появились земства — органы местного самоуправления. Они занимались школами, медициной, дорогами и хозяйственными вопросами."),
    "court": ("Судебная реформа", "Реформа 1864 года ввела более независимый суд, гласность процесса, состязательность сторон и суд присяжных."),
    "army": ("Военная реформа", "Военные преобразования Дмитрия Милютина включали переход к всеобщей воинской повинности в 1874 году и сокращение срока службы."),
    "result": ("Итоги эпохи", "Реформы модернизировали Россию, изменили управление и расширили гражданские права. Однако преобразования были неполными, сохранялись социальные противоречия.")
}

def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Отмена крепостного права", callback_data="serf")],
        [InlineKeyboardButton("Земская реформа", callback_data="zemstvo"),
         InlineKeyboardButton("Судебная реформа", callback_data="court")],
        [InlineKeyboardButton("Военная реформа", callback_data="army"),
         InlineKeyboardButton("Великие реформы", callback_data="reform")],
        [InlineKeyboardButton("Итоги эпохи", callback_data="result")],
        [InlineKeyboardButton("🎓 Викторина", callback_data="quiz")]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🏛️ ДВЕ ЭПОХИ: АЛЕКСАНДР II\n\n"
        "Добро пожаловать в исторический бот!\n"
        "Здесь ты узнаешь о правлении Александра II, "
        "главных реформах и их последствиях.\n\n"
        "Выбери интересующую тему:"
    )
    if IMAGE_URL:
        await update.message.reply_photo(
            photo=IMAGE_URL, caption=text, reply_markup=menu()
        )
    else:
        await update.message.reply_text(text, reply_markup=menu())

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Команды:\n/start — главное меню\n/help — помощь\n/quiz — викторина"
    )

async def quiz_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_quiz(update.message)

async def send_quiz(message):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("1861 год", callback_data="right")],
        [InlineKeyboardButton("1864 год", callback_data="wrong")],
        [InlineKeyboardButton("1874 год", callback_data="wrong")]
    ])
    await message.reply_text(
        "❓ В каком году Александр II отменил крепостное право?",
        reply_markup=keyboard
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    key = query.data

    if key == "quiz":
        await send_quiz(query.message)
        return

    if key in ("right", "wrong"):
        if key == "right":
            text = "✅ Верно! Крепостное право было отменено в 1861 году."
        else:
            text = "❌ Правильный ответ — 1861 год. Попробуй ещё раз!"
        await query.message.reply_text(text, reply_markup=menu())
        return

    title, body = TOPICS.get(key, ("История", "Выбери тему в меню."))
    await query.message.reply_text(
        f"📚 {title}\n\n{body}", reply_markup=menu()
    )

def main():
    if not TOKEN:
        raise RuntimeError("Не задан TELEGRAM_BOT_TOKEN")

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("quiz", quiz_cmd))
    app.add_handler(CallbackQueryHandler(buttons))
    app.run_polling()

if __name__ == "__main__":
    main()
