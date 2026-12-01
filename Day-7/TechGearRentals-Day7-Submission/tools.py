
import csv
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field, field_validator

# Load API key
load_dotenv()

# Initialize the AI model
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    max_retries=3
)

# Tech Gear Rentals catalogue (price per day)
CATALOG = {
    "camera": 1200,
    "ps5": 800,
    "iphone": 1000,
    "laptop": 700,
    "drone": 1500,
    "projector": 900,
    "speaker": 500
}

# Rental validation
class Rental(BaseModel):
    name: str = Field(min_length=1)
    item: str
    days: int = Field(gt=0, le=30)
    quantity: int = Field(gt=0, le=10)

    @field_validator("item")
    @classmethod
    def validate_item(cls, value):
        value = value.strip().lower()

        if value not in CATALOG:
            raise ValueError("Product is not available")

        return value


# Display available products
def show_catalog():
    return "\n".join(
        f"{item.title()}: Rs.{price}/day"
        for item, price in CATALOG.items()
    )


# Calculate rental amount
def calculate_total(item, days, quantity=1):
    item = item.strip().lower()

    if item not in CATALOG:
        raise ValueError("Invalid product")

    if days <= 0 or quantity <= 0:
        raise ValueError("Invalid rental duration or quantity")

    return CATALOG[item] * days * quantity


# Prepare a validated rental draft
def prepare_rental(name, item, days, quantity=1):
    rental = Rental(
        name=name,
        item=item,
        days=days,
        quantity=quantity
    )

    draft = rental.model_dump()

    draft["daily_price"] = CATALOG[rental.item]

    draft["total"] = calculate_total(
        rental.item,
        rental.days,
        rental.quantity
    )

    return draft


# Save rental after owner approval
def save_rental(rental, *, approved=False):
    if approved is not True:
        raise PermissionError("Owner approval required")

    path = Path(__file__).parent / "data" / "rentals.csv"

    path.parent.mkdir(parents=True, exist_ok=True)

    is_new = not path.exists() or path.stat().st_size == 0

    fields = [
        "name",
        "item",
        "days",
        "quantity",
        "daily_price",
        "total"
    ]

    with open(path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)

        if is_new:
            writer.writeheader()

        writer.writerow(rental)

    return "Rental saved successfully"
