import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler

TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context):
    keyboard = [
        [InlineKeyboardButton("🎬 Kino katalogi", callback_data="catalog")],
        [InlineKeyboardButton("🔎 Kino qidirish", callback_data="search")],
        [InlineKeyboardButton("⭐ Mashhur kinolar", callback_data="popular")],
        [InlineKeyboardButton("ℹ️ Bot haqida", callback_data="about")]
    ]

    await update.message.reply_text(
        "🎬 ZEROXY CINEMA\n\n"
        "Kino olamiga xush kelibsiz!\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def buttons(update: Update, context):
    query = update.callback_query
    await query.answer()

    messages = {
        "catalog": "🎬 Kino katalogi hozircha bo'sh.",
        "search": "🔎 Kino qidirish tez orada ishga tushadi.",
        "popular": "⭐ Mashhur kinolar bo'limi.",
        "about": "🎥 ZEROXY CINEMA"
    }

    await query.edit_message_text(
        messages.get(query.data, "Noma'lum bo'lim")
    )

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))

    app.run_polling()

if __name__ == "__main__":
    main()
