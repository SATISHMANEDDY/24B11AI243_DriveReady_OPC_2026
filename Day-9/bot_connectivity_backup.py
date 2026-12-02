import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to TechGear Rentals AI!\n\n"
        "Your intelligent rental assistant.\n\n"
        "/start - Start the bot\n"
        "/myid - Get your Chat ID\n"
        "/help - Get assistance"
    )

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Your Telegram Chat ID: {update.effective_chat.id}"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "TechGear Rentals AI\n\n"
        "Camera | PS5 | iPhone | Laptop\n"
        "Drone | Projector | Speaker"
    )

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Message received: {update.message.text}\n"
        "Telegram connection successful!"
    )

def main():
    if not TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN is missing in .env")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, on_message)
    )

    print("TechGear Rentals Telegram Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
