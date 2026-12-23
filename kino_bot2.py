import os
import sqlite3
import logging

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

# =========================
# SOZLAMALAR
# =========================

TOKEN = os.getenv("9091089447:AAFDKY-3f9tLoS9SzOd0kUOBA-KwaC-k_vE")

ADMIN_ID = 7614158243
CHANNEL = "@ZeroxyTV"

logging.basicConfig(level=logging.INFO)

TITLE, VIDEO, DELETE, BROADCAST = range(4)

# =========================
# DATABASE
# =========================

db = sqlite3.connect("kino.db", check_same_thread=False)
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS movies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    file_id TEXT
)
""")

db.commit()


def add_user(user_id):
    cursor.execute(
        "INSERT OR IGNORE INTO users VALUES (?)",
        (user_id,)
    )
    db.commit()


# =========================
# OBUNANI TEKSHIRISH
# =========================

async def check_sub(user_id, context):

    try:
        member = await context.bot.get_chat_member(
            CHANNEL, user_id
        )

        return member.status in [
            "member", "administrator", "creator"
        ]

    except Exception:
        return False


async def subscription(update, context):

    keyboard = [
        [
            InlineKeyboardButton(
                "📢 Kanalga obuna bo'lish",
                url="https://t.me/ZeroxyTV"
            )
        ],
        [
            InlineKeyboardButton(
                "✅ Tekshirish",
                callback_data="check_sub"
            )
        ]
    ]

    text = (
        "🔒 ZEROXY CINEMA\n\n"
        "Botdan foydalanish uchun kanalimizga "
        "obuna bo'ling!"
    )

    markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await update.callback_query.edit_message_text(
            text,
            reply_markup=markup
        )
    else:
        await update.message.reply_text(
            text,
            reply_markup=markup
        )


# =========================
# START
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id
    add_user(user_id)

    if user_id != ADMIN_ID:
        if not await check_sub(user_id, context):
            await subscription(update, context)
            return

    keyboard = [
        [
            InlineKeyboardButton(
                "🎬 Kino katalogi",
                callback_data="catalog"
            )
        ],
        [
            InlineKeyboardButton(
                "🔎 Kino qidirish",
                callback_data="search"
            )
        ],
        [
            InlineKeyboardButton(
                "ℹ️ Bot haqida",
                callback_data="about"
            )
        ]
    ]

    if user_id == ADMIN_ID:
        keyboard.append([
            InlineKeyboardButton(
                "👨‍💻 ADMIN PANEL",
                callback_data="admin"
            )
        ])

    await update.message.reply_text(
        "🎬 ZEROXY CINEMA\n\n"
        "Kino olamiga xush kelibsiz!\n\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# =========================
# ADMIN PANEL
# =========================

async def admin_panel(update, context):

    query = update.callback_query
    await query.answer()

    if query.from_user.id != ADMIN_ID:
        return

    keyboard = [
        [
            InlineKeyboardButton(
                "➕ Kino qo'shish",
                callback_data="add"
            )
        ],
        [
            InlineKeyboardButton(
                "📋 Kinolar ro'yxati",
                callback_data="list"
            )
        ],
        [
            InlineKeyboardButton(
                "🗑 Kino o'chirish",
                callback_data="delete"
            )
        ],
        [
            InlineKeyboardButton(
                "📊 Statistika",
                callback_data="stats"
            )
        ],
        [
            InlineKeyboardButton(
                "📢 Xabar yuborish",
                callback_data="broadcast"
            )
        ],
        [
            InlineKeyboardButton(
                "🏠 Asosiy menyu",
                callback_data="home"
            )
        ]
    ]

    await query.edit_message_text(
        "👨‍💻 ZEROXY ADMIN PANEL\n\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# =========================
# BUTTONS
# =========================

async def buttons(update, context):

    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data

    if data == "check_sub":

        if await check_sub(user_id, context):
            await query.edit_message_text(
                "✅ Obuna tasdiqlandi!\n/start buyrug'ini yuboring."
            )
        else:
            await subscription(update, context)

        return

    if user_id != ADMIN_ID:
        if not await check_sub(user_id, context):
            await subscription(update, context)
            return

    if data == "admin" and user_id == ADMIN_ID:
        await admin_panel(update, context)

    elif data == "home":
        await query.edit_message_text(
            "🏠 Asosiy menyu uchun /start yuboring."
        )

    elif data == "catalog":
        cursor.execute("SELECT id, title FROM movies")
        movies = cursor.fetchall()

        if not movies:
            await query.edit_message_text(
                "🎬 Hozircha katalog bo'sh."
            )
            return

        keyboard = []

        for movie_id, title in movies:
            keyboard.append([
                InlineKeyboardButton(
                    title,
                    callback_data=f"movie_{movie_id}"
                )
            ])

        await query.edit_message_text(
            "🎬 Kino katalogi:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("movie_"):
        movie_id = int(data.split("_")[1])

        cursor.execute(
            "SELECT title, file_id FROM movies WHERE id=?",
            (movie_id,)
        )

        movie = cursor.fetchone()

        if movie:
            await context.bot.send_video(
                chat_id=user_id,
                video=movie[1],
                caption=f"🎬 {movie[0]}"
            )

    elif data == "search":
        await query.edit_message_text(
            "🔎 Kino qidirish funksiyasi keyingi bosqichda qo'shiladi."
        )

    elif data == "about":
        await query.edit_message_text(
            "🎬 ZEROXY CINEMA\n"
            "Professional kino katalogi."
        )

    elif data == "stats" and user_id == ADMIN_ID:
        cursor.execute("SELECT COUNT(*) FROM users")
        users = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM movies")
        movies = cursor.fetchone()[0]

        await query.edit_message_text(
            f"📊 STATISTIKA\n\n"
            f"👥 Foydalanuvchilar: {users}\n"
            f"🎬 Kinolar: {movies}"
        )

    elif data == "list" and user_id == ADMIN_ID:
        cursor.execute("SELECT id, title FROM movies")
        movies = cursor.fetchall()

        text = "📋 KINOLAR RO'YXATI\n\n"

        for movie_id, title in movies:
            text += f"🆔 {movie_id} — {title}\n"

        await query.edit_message_text(
            text if movies else "Katalog bo'sh."
        )


# =========================
# KINO QO'SHISH
# =========================

async def add_start(update, context):

    query = update.callback_query
    await query.answer()

    if query.from_user.id != ADMIN_ID:
        return ConversationHandler.END

    await query.edit_message_text(
        "🎬 Kino nomini yuboring:"
    )

    return TITLE


async def get_title(update, context):

    context.user_data["movie_title"] = update.message.text

    await update.message.reply_text(
        "📹 Endi kino videosini yuboring:"
    )

    return VIDEO


async def get_video(update, context):

    if not update.message.video:
        await update.message.reply_text(
            "Iltimos, video fayl yuboring."
        )
        return VIDEO

    title = context.user_data["movie_title"]
    file_id = update.message.video.file_id

    cursor.execute(
        "INSERT INTO movies (title, file_id) VALUES (?, ?)",
        (title, file_id)
    )

    db.commit()

    await update.message.reply_text(
        f"✅ Kino muvaffaqiyatli qo'shildi!\n\n"
        f"🎬 {title}"
    )

    return ConversationHandler.END


# =========================
# KINO O'CHIRISH
# =========================

async def delete_start(update, context):

    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        "🗑 O'chiriladigan kino ID raqamini yuboring:"
    )

    return DELETE


async def delete_movie(update, context):

    try:
        movie_id = int(update.message.text)

        cursor.execute(
            "DELETE FROM movies WHERE id=?",
            (movie_id,)
        )

        db.commit()

        await update.message.reply_text(
            "✅ Kino o'chirildi."
            if cursor.rowcount > 0
            else "❌ Bunday ID topilmadi."
        )

    except ValueError:
        await update.message.reply_text(
            "Faqat raqam yuboring."
        )
        return DELETE

    return ConversationHandler.END


# =========================
# XABAR YUBORISH
# =========================

async def broadcast_start(update, context):

    query = update.callback_query
    await query.answer()

    await query.edit_message_text(
        "📢 Barcha foydalanuvchilarga yuboriladigan matnni yozing:"
    )

    return BROADCAST


async def broadcast_send(update, context):

    if update.effective_user.id != ADMIN_ID:
        return ConversationHandler.END

    cursor.execute("SELECT user_id FROM users")
    users = cursor.fetchall()

    success = 0

    for (user_id,) in users:
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=update.message.text
            )
            success += 1

        except Exception:
            pass

    await update.message.reply_text(
        f"📢 Yuborildi: {success} ta foydalanuvchiga."
    )

    return ConversationHandler.END


# =========================
# MAIN
# =========================

def main():

    if not TOKEN:
        raise ValueError("BOT_TOKEN sozlanmagan!")

    app = Application.builder().token(TOKEN).build()

    conv = ConversationHandler(

        entry_points=[
            CallbackQueryHandler(add_start, pattern="^add$"),
            CallbackQueryHandler(delete_start, pattern="^delete$"),
            CallbackQueryHandler(broadcast_start, pattern="^broadcast$")
        ],

        states={

            TITLE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_title
                )
            ],

            VIDEO: [
                MessageHandler(
                    filters.VIDEO,
                    get_video
                )
            ],

            DELETE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    delete_movie
                )
            ],

            BROADCAST: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    broadcast_send
                )
            ]

        },

        fallbacks=[
            CommandHandler("start", start)
        ],

        allow_reentry=True
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(buttons))

    print("ZEROXY CINEMA ishga tushdi!")

    app.run_polling()


if __name__ == "__main__":
    main()
