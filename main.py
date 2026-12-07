import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, ContextTypes
)

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
PORT = int(os.environ.get("PORT", "10000"))
BASE_URL = os.environ["RENDER_EXTERNAL_URL"].rstrip("/")
IMAGE_URL = os.getenv("START_IMAGE_URL", "")

TOPICS = {
    "reform": ("Великие реформы", "Александр II провёл масштабные преобразования: отмену крепостного права, земскую, судебную, военную и городскую реформы."),
    "serf": ("Отмена крепостного права", "19 февраля 1861 года Александр II подписал манифест об отмене крепостного права. Крестьяне получили личную свободу."),
    "zemstvo": ("Земская реформа", "В 1864 году появились земства — органы местного самоуправления. Они занимались школами, медициной и дорогами."),
    "court": ("Судебная реформа", "Реформа 1864 года ввела гласность процесса, состязательность сторон и суд присяжных."),
    "army": ("Военная реформа", "Военные преобразования Дмитрия Милютина включали переход к всеобщей воинской повинности в 1874 году."),
    "result": ("Итоги эпохи", "Реформы модернизировали Россию, изменили управление и расширили гражданские права. Однако преобразования были неполными.")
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

async def quiz_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_quiz(update.message)

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    key = query.data

    if key == "quiz":
        await send_quiz(query.message)
        return

    if key in ("right", "wrong"):
        answer = (
            "✅ Верно! Это произошло в 1861 году."
            if key == "right"
            else "❌ Правильный ответ — 1861 год."
        )
        await query.message.reply_text(answer, reply_markup=menu())
        return

    title, body = TOPICS.get(key, ("История", "Выбери тему."))
    await query.message.reply_text(
        f"📚 {title}\n\n{body}", reply_markup=menu()
    )

async def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("quiz", quiz_cmd))
    app.add_handler(CallbackQueryHandler(buttons))

    await app.initialize()
    await app.start()
    await app.updater.start_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path=TOKEN,
        webhook_url=f"{BASE_URL}/{TOKEN}"
    )

    import asyncio
    await asyncio.Event().wait()

if __name__ == "__main__":
    import asyncio
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
