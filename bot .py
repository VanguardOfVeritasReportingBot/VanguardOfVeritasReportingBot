import os
import datetime

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    ContextTypes,
    filters,
)

TOKEN = "8579638880:AAEbArjGwhoY6eihdxiYYBpgyibejmV4O7s"

# Make sure media folder exists
MEDIA_DIR = "media"
os.makedirs(MEDIA_DIR, exist_ok=True)

LOG_FILE = "reports.log"


def log_report(username: str, content: str):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {username}: {content}\n")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bot is now running. Send your report anytime.")


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    text = update.message.text

    log_report(user.username, text)
    print(f"New report from {user.username}: {text}")

    await update.message.reply_text("Text report received. Thank you.")


async def handle_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    file = None
    file_type = ""

    # Photo
    if update.message.photo:
        file = update.message.photo[-1]
        file_type = "photo"
        ext = ".jpg"

    # Video
    elif update.message.video:
        file = update.message.video
        file_type = "video"
        ext = ".mp4"

    # Document (could be anything)
    elif update.message.document:
        file = update.message.document
        file_type = "document"
        ext = "_" + file.file_name

    if file is None:
        return

    # Download path
    filename = f"{file_type}_{user.username}_{timestamp}{ext}"
    filepath = os.path.join(MEDIA_DIR, filename)

    # Actually download
    new_file = await file.get_file()
    await new_file.download_to_drive(filepath)

    # Log entry
    log_report(user.username, f"{file_type} saved as {filename}")

    print(f"{file_type.capitalize()} received from {user.username}: saved as {filename}")
    await update.message.reply_text(f"{file_type.capitalize()} received and saved.")


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(MessageHandler(filters.PHOTO | filters.VIDEO | filters.Document.ALL, handle_media))

    app.run_polling()


if __name__ == "__main__":
    main()
