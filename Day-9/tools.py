
import os
import csv
from pathlib import Path
from datetime import datetime

# Keep application data on D: drive
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = DATA_DIR / "cache"

DATA_DIR.mkdir(exist_ok=True)
CACHE_DIR.mkdir(exist_ok=True)

os.environ["HF_HOME"] = str(CACHE_DIR / "huggingface")
os.environ["XDG_CACHE_HOME"] = str(CACHE_DIR)
os.environ["ONNX_HOME"] = str(CACHE_DIR / "onnx")

import chromadb

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool

load_dotenv(BASE_DIR / ".env")

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

# Rental catalogue: price per day in INR
MENU = {
    "camera": 800,
    "ps5": 1000,
    "iphone": 1200,
    "laptop": 700,
    "drone": 1500,
    "projector": 600,
    "speaker": 400
}

HOURS = {
    "monday": "9 AM - 8 PM",
    "tuesday": "9 AM - 8 PM",
    "wednesday": "9 AM - 8 PM",
    "thursday": "9 AM - 8 PM",
    "friday": "9 AM - 8 PM",
    "saturday": "9 AM - 8 PM",
    "sunday": "10 AM - 5 PM"
}

FAQS = {
    "faq1": "We rent cameras, PS5 consoles, iPhones, laptops, drones, projectors and speakers.",
    "faq2": "Rental prices are calculated per day.",
    "faq3": "A valid government ID is required.",
    "faq4": "Every booking requires owner approval.",
    "faq5": "Delivery availability must be confirmed by the owner.",
    "faq6": "Late returns may attract additional charges.",
    "faq7": "Customers must return equipment in good condition.",
    "faq8": "Security deposits depend on the rented product.",
    "faq9": "Customers can request multiple products.",
    "faq10": "Cancellation requests are reviewed by the owner.",
    "faq11": "Equipment availability must be confirmed before booking.",
    "faq12": "An invoice is generated after booking approval."
}

# Persistent knowledge base
client = chromadb.PersistentClient(
    path=str(DATA_DIR / "chroma")
)

faq = client.get_or_create_collection(
    name="techgear_faq"
)

faq.upsert(
    ids=list(FAQS.keys()),
    documents=list(FAQS.values())
)


@tool
def get_price(item: str, days: int = 1, quantity: int = 1) -> str:
    """Calculate the rental price for an item, duration and quantity."""

    item = item.lower().strip()

    if item not in MENU:
        return "Product not available in the catalogue."

    if days < 1 or quantity < 1:
        return "Days and quantity must be positive."

    rate = MENU[item]
    total = rate * days * quantity

    return (
        f"Item: {item}\n"
        f"Daily rate: Rs {rate}\n"
        f"Days: {days}\n"
        f"Quantity: {quantity}\n"
        f"Total rental cost: Rs {total}"
    )


@tool
def is_open(day: str) -> str:
    """Return business hours for the requested day."""

    day = day.lower().strip()

    return HOURS.get(
        day,
        "Please provide a valid weekday."
    )


@tool
def search_faq(question: str) -> str:
    """Search the rental business knowledge base."""

    result = faq.query(
        query_texts=[question],
        n_results=3
    )

    documents = result.get("documents", [[]])[0]

    return "\n".join(documents)


def save_booking(booking: dict) -> None:
    """Save an approved rental booking to CSV."""

    if booking.get("approved") is not True:
        raise ValueError("Booking requires owner approval.")

    file_path = DATA_DIR / "bookings.csv"

    fields = [
        "booking_id",
        "name",
        "item",
        "days",
        "quantity",
        "total",
        "status",
        "created_at"
    ]

    # Prevent duplicate booking records
    if file_path.exists():
        with file_path.open(
            "r", newline="", encoding="utf-8"
        ) as file:
            for row in csv.DictReader(file):
                if row["booking_id"] == booking["booking_id"]:
                    return

    exists = file_path.exists() and file_path.stat().st_size > 0

    with file_path.open(
        "a", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        if not exists:
            writer.writeheader()

        writer.writerow({
            "booking_id": booking["booking_id"],
            "name": booking["name"],
            "item": booking["item"],
            "days": booking["days"],
            "quantity": booking["quantity"],
            "total": booking["total"],
            "status": "Confirmed",
            "created_at": datetime.now().isoformat()
        })

# ==========================================
# DAY 9 - GOOGLE SHEETS INTEGRATION
# ==========================================

import gspread
import logging

logger = logging.getLogger("techgear.sheets")

# Preserve the existing local CSV function
save_booking_csv = save_booking


def get_booking_worksheet():
    sheet_id = os.getenv("SHEET_ID")

    if not sheet_id:
        raise ValueError("SHEET_ID is not configured")

    credentials_path = BASE_DIR / "credentials.json"

    client = gspread.service_account(
        filename=str(credentials_path)
    )

    return client.open_by_key(sheet_id).sheet1


def save_booking(booking):
    if booking.get("approved") is not True:
        raise PermissionError(
            "Booking requires owner approval"
        )

    booking_id = str(booking["booking_id"])

    try:
        worksheet = get_booking_worksheet()

        # Prevent duplicate booking records
        existing_ids = worksheet.col_values(1)

        if booking_id in existing_ids:
            return "Booking already recorded in Google Sheets"

        row = [
            booking_id,
            booking["name"],
            booking["item"],
            booking["days"],
            booking["quantity"],
            booking["total"],
            "CONFIRMED",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ]

        worksheet.append_row(
            row,
            value_input_option="RAW"
        )

        logger.info(
            "Booking saved to Google Sheets: %s",
            booking_id
        )

        return "Booking saved successfully to Google Sheets"

    except Exception as exc:
        logger.warning(
            "Google Sheets failed: %s. Using CSV fallback.",
            type(exc).__name__
        )

        return save_booking_csv(booking)

# ==========================================
# DAY 9 - GMAIL INTEGRATION
# ==========================================

import smtplib
import ssl
from email.message import EmailMessage


def send_booking_email(booking):
    if booking.get("approved") is not True:
        raise PermissionError("Booking requires owner approval")

    sender = os.getenv("GMAIL_ADDRESS", "").strip()
    password = "".join(
        os.getenv("GMAIL_APP_PASSWORD", "").split()
    )
    receiver = os.getenv("OWNER_EMAIL", "").strip()

    if not sender or not receiver or len(password) != 16:
        logger.warning("Gmail configuration incomplete")
        return False

    message = EmailMessage()

    message["Subject"] = (
        f"TechGear Rentals - Booking Confirmed "
        f"#{booking['booking_id']}"
    )

    message["From"] = sender
    message["To"] = receiver

    message.set_content(f"""
TECHGEAR RENTALS AI V4.0
========================================

BOOKING CONFIRMATION

Booking ID : {booking['booking_id']}
Customer   : {booking['name']}
Product    : {booking['item'].title()}
Duration   : {booking['days']} days
Quantity   : {booking['quantity']}
Total      : INR {booking['total']}
Status     : CONFIRMED

Approved by: Business Owner

========================================
This invoice was automatically generated
by the TechGear Rentals Operations Agent.

Thank you,
TechGear Rentals AI
""")

    try:
        with smtplib.SMTP(
            "smtp.gmail.com", 587, timeout=30
        ) as server:
            server.ehlo()
            server.starttls(
                context=ssl.create_default_context()
            )
            server.ehlo()
            server.login(sender, password)
            server.send_message(message)

        logger.info(
            "Booking email sent: %s",
            booking["booking_id"]
        )

        return True

    except Exception as exc:
        logger.warning(
            "Email delivery failed: %s",
            type(exc).__name__
        )
        return False


# Preserve existing Google Sheets and CSV storage
save_booking_storage = save_booking


def save_booking(booking):
    result = save_booking_storage(booking)

    if "already" not in str(result).lower():
        send_booking_email(booking)

    return result

