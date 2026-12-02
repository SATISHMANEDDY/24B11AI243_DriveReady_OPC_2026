
import os
import uuid
import asyncio
import logging
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from langgraph.types import Command

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

from team import team
from tools import MENU

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OWNER_CHAT_ID = int(os.getenv("OWNER_CHAT_ID", "0"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            BASE_DIR / "debug.log", encoding="utf-8"
        ),
        logging.StreamHandler(),
    ],
)

logging.getLogger("httpx").setLevel(logging.CRITICAL)
logging.getLogger("httpcore").setLevel(logging.CRITICAL)

log = logging.getLogger("techgear")

sessions = {}
pending_bookings = {}


def get_config(chat_id):
    if chat_id not in sessions:
        sessions[chat_id] = uuid.uuid4().hex

    return {
        "configurable": {
            "thread_id": sessions[chat_id]
        },
        "recursion_limit": 15,
    }


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to TechGear Rentals AI V4.0!\n\n"
        "Your intelligent equipment rental assistant.\n\n"
        "Ask me about products, prices, rental policies "
        "or make a booking.\n\n"
        "/menu - Product catalogue\n"
        "/myid - Your Telegram ID\n"
        "/new - New conversation\n"
        "/help - Assistance"
    )


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Your Telegram Chat ID: {update.effective_chat.id}"
    )


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    catalogue = "\n".join(
        f"{item.title()} - Rs {price}/day"
        for item, price in MENU.items()
    )

    await update.message.reply_text(
        "TechGear Rentals Catalogue\n\n" + catalogue
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "You can ask me:\n\n"
        "What is the price of a camera?\n"
        "Are you open on Sunday?\n"
        "I want to rent two laptops for three days.\n\n"
        "All bookings require owner approval."
    )


async def new_session(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if any(
        booking["chat_id"] == chat_id
        for booking in pending_bookings.values()
    ):
        await update.message.reply_text(
            "Please wait for your pending booking decision."
        )
        return

    sessions[chat_id] = uuid.uuid4().hex

    await update.message.reply_text(
        "New conversation started. How can I help you?"
    )


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    message = update.message.text

    if any(
        booking["chat_id"] == chat_id
        for booking in pending_bookings.values()
    ):
        await update.message.reply_text(
            "Your booking is awaiting owner approval."
        )
        return

    config = get_config(chat_id)

    await context.bot.send_chat_action(
        chat_id=chat_id,
        action="typing"
    )

    try:
        state = {
            "request_id": uuid.uuid4().hex,
            "message": message,
            "role": (
                "owner"
                if chat_id == OWNER_CHAT_ID
                else "customer"
            ),
            "reply": "",
            "booking": None,
            "approved": False,
            "invoice": "",
            "post": "",
        }

        result = await asyncio.to_thread(
            team.invoke, state, config
        )

        interrupts = result.get("__interrupt__", [])

        if interrupts:
            booking = interrupts[0].value["booking"]
            booking_id = uuid.uuid4().hex

            pending_bookings[booking_id] = {
                "chat_id": chat_id,
                "config": config,
                "booking": booking,
            }

            keyboard = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "Approve",
                        callback_data=f"yes:{booking_id}"
                    ),
                    InlineKeyboardButton(
                        "Decline",
                        callback_data=f"no:{booking_id}"
                    ),
                ]
            ])

            details = (
                "NEW RENTAL BOOKING\n\n"
                f"Customer: {booking['name']}\n"
                f"Product: {booking['item']}\n"
                f"Quantity: {booking['quantity']}\n"
                f"Duration: {booking['days']} days\n"
                f"Total: Rs {booking['total']}"
            )

            try:
                await context.bot.send_message(
                    chat_id=OWNER_CHAT_ID,
                    text=details,
                    reply_markup=keyboard,
                )
            except Exception:
                pending_bookings.pop(booking_id, None)
                sessions.pop(chat_id, None)
                raise

            await update.message.reply_text(
                details
                + "\n\nYour booking is awaiting owner approval."
            )

        else:
            reply = result.get("reply") or "How can I help you?"
            for i in range(0, len(reply), 4000):
                await update.message.reply_text(reply[i:i + 4000])

    except Exception as exc:
        log.error("Request failed: %s", type(exc).__name__)

        await update.message.reply_text(
            "Something went wrong. Please try again."
        )


async def approval_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query

    if query.from_user.id != OWNER_CHAT_ID:
        await query.answer(
            "Only the owner can approve bookings.",
            show_alert=True
        )
        return

    await query.answer()

    decision, booking_id = query.data.split(":", 1)

    pending = pending_bookings.get(booking_id)

    if not pending:
        await query.edit_message_text(
            "This booking is no longer pending."
        )
        return

    try:
        result = await asyncio.to_thread(
            team.invoke,
            Command(resume=decision),
            pending["config"],
        )

        pending_bookings.pop(booking_id, None)

        status = (
            "Booking approved"
            if decision == "yes"
            else "Booking declined"
        )

        await query.edit_message_text(
            query.message.text + "\n\n" + status
        )

        await context.bot.send_message(
            chat_id=pending["chat_id"],
            text=result.get("reply") or status,
        )

    except Exception as exc:
        log.error("Approval failed: %s", type(exc).__name__)

        await context.bot.send_message(
            chat_id=OWNER_CHAT_ID,
            text="Approval processing failed. Check local records before retrying."
        )


def main():
    if not TOKEN:
        raise ValueError("Telegram bot token is missing")

    if not OWNER_CHAT_ID:
        raise ValueError("Owner Chat ID is missing")

    app = (
        Application.builder()
        .token(TOKEN)
        .concurrent_updates(False)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("new", new_session))

    app.add_handler(
        CallbackQueryHandler(
            approval_callback,
            pattern=r"^(yes|no):[a-f0-9]+$"
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE,
            on_message
        )
    )

    print("=" * 50)
    print("TechGear Rentals AI V4.0")
    print("Multi-Agent Telegram Bot Running")
    print("=" * 50)

    app.run_polling()


if __name__ == "__main__":
    main()
