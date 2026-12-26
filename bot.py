import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

users = {}

def main_menu():
    keyboard = [
        [InlineKeyboardButton("🎬 Создать видео", callback_data="text")],
        [InlineKeyboardButton("🖼 Фото в видео", callback_data="photo")],
        [InlineKeyboardButton("⚙️ Настройки", callback_data="settings")],
        [InlineKeyboardButton("📂 Мои видео", callback_data="history")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")]
    ]
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔥 Добро пожаловать в FreeMotion AI!\n\n"
        "Твой ИИ-помощник для создания видео.\n\n"
        "Выбирай действие:",
        reply_markup=main_menu()
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "text":
        users[query.from_user.id] = "text"
        await query.message.reply_text(
            "🎬 Напиши описание видео, которое хочешь создать."
        )

    elif query.data == "photo":
        users[query.from_user.id] = "photo"
        await query.message.reply_text(
            "🖼 Отправь фотографию, которую хочешь оживить."
        )

    elif query.data == "settings":
        keyboard = [
            [InlineKeyboardButton("360p", callback_data="q360")],
            [InlineKeyboardButton("480p", callback_data="q480")],
            [InlineKeyboardButton("720p", callback_data="q720")],
            [InlineKeyboardButton("1080p", callback_data="q1080")]
        ]
        await query.message.reply_text(
            "⚙️ Выбери качество видео:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data.startswith("q"):
        await query.message.reply_text(
            "Качество сохранено: " + query.data[1:] + "p"
        )

    elif query.data == "history":
        await query.message.reply_text(
            "📂 Здесь будут храниться твои последние видео."
        )

    elif query.data == "help":
        await query.message.reply_text(
            "ℹ️ FreeMotion AI\n\n"
            "Создание видео из текста и фотографий.\n"
            "Выбор качества и длительности."
        )


async def receive_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    mode = users.get(user_id)

    if mode == "text" and update.message.text:
        await update.message.reply_text(
            "✅ Описание получено!\n\n"
            "Генератор видео подключим на следующем этапе."
        )

    elif mode == "photo" and update.message.photo:
        await update.message.reply_text(
            "✅ Фотография получена!\n\n"
            "Генератор фото в видео подключим на следующем этапе."
        )

    else:
        await update.message.reply_text(
            "Используй меню, чтобы выбрать действие.",
            reply_markup=main_menu()
        )


def main():
    if not TOKEN:
        raise RuntimeError("Не задан TELEGRAM_BOT_TOKEN")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(
        MessageHandler(
            filters.TEXT | filters.PHOTO,
            receive_message
        )
    )

    print("FreeMotion AI запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()
