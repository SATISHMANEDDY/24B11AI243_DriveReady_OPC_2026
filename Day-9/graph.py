
import logging

from typing import Literal
from typing_extensions import TypedDict, Annotated

from pydantic import BaseModel, Field

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    SystemMessage
)

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from tools import (
    llm,
    show_catalog,
    prepare_rental,
    save_rental
)


# ==========================================
# PRIVATE ERROR LOGGING
# ==========================================

logger = logging.getLogger("techgear")
logger.setLevel(logging.ERROR)
logger.propagate = False

if not logger.handlers:
    handler = logging.FileHandler(
        "debug.log",
        encoding="utf-8"
    )
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s"
        )
    )
    logger.addHandler(handler)


# ==========================================
# AI PERSONALITY
# ==========================================

SYSTEM_PROMPT = """
You are Tech Gear AI, an intelligent, friendly,
general-purpose conversational AI assistant.

Behave naturally like a modern AI assistant.

GENERAL INSTRUCTIONS:

- Answer the user's latest message directly.
- Understand the meaning behind spelling mistakes.
- Never repeat your introduction unnecessarily.
- Remember previous conversation details.
- Understand casual and informal conversations.
- Answer general knowledge questions.
- Explain programming, technology and education.
- Help with mathematics and creative writing.
- Understand English, Telugu, Tenglish and Hinglish.
- Respond in the same language as the user.
- Match the user's conversational tone.
- Be friendly, helpful and context-aware.
- Do not force unrelated questions into rentals.
- Admit uncertainty when necessary.
- Never display internal errors or debugging details.

RENTAL INSTRUCTIONS:

- Use the official product catalogue.
- Never invent prices or discounts.
- Never claim real-time stock availability.
- Remember the customer's name.
- Understand product spelling mistakes.
- Use the latest product requested by the customer.
- Ask only for missing rental information.
- Quantity defaults to one.
- Never confirm bookings before owner approval.
- Never claim that payments have been completed.

Required rental information:

1. Customer name
2. Product
3. Number of days
4. Quantity

EXAMPLES:

User: hii bro
Assistant: Hey bro! How are you doing?

User: my nme is stish
Assistant: Nice to meet you, Stish!

User: i wnt i phone for shoot
Assistant: Sure! An iPhone costs Rs.1000 per day.
How many days do you need it for?

User: actually i wnt ps5
Assistant: No problem! A PS5 costs Rs.800 per day.
How long would you like to rent it?

User: what is python
Assistant: Python is a beginner-friendly programming
language used in AI, automation and web development.

Always respond specifically to the latest message.
"""


# ==========================================
# RENTAL REQUEST SCHEMA
# ==========================================

class RentalRequest(BaseModel):

    intent: Literal[
        "general",
        "rental",
        "incomplete"
    ]

    name: str | None = None

    item: str | None = None

    days: int | None = None

    # Accept null quantities without validation errors
    quantity: int | None = Field(default=1)


# ==========================================
# SHARED STATE
# ==========================================

class RentalState(TypedDict, total=False):

    messages: Annotated[list, add_messages]

    message: str

    rental: dict | None

    approved: bool

    reply: str


# ==========================================
# CONVERSATION HISTORY
# ==========================================

def get_history(state):

    messages = state.get("messages", [])

    history = []

    for msg in messages[-20:]:

        if isinstance(msg, HumanMessage):

            history.append(
                f"Customer: {msg.content}"
            )

        elif isinstance(msg, AIMessage):

            history.append(
                f"Assistant: {msg.content}"
            )

    return "\n".join(history)


# ==========================================
# GENERATE NATURAL AI RESPONSE
# ==========================================

def generate_response(
    state,
    latest_message,
    extra=""
):

    system = (
        SYSTEM_PROMPT
        + "\n\nOFFICIAL PRODUCT CATALOGUE:\n"
        + show_catalog()
        + "\n\nADDITIONAL INSTRUCTIONS:\n"
        + extra
    )

    history = get_history(state)

    user_prompt = f"""
Previous conversation:
{history}

Latest customer message:
{latest_message}

Answer the latest customer message directly.

Do not repeat previous greetings.

Use previous conversation only when relevant.
"""

    try:

        response = llm.invoke([
            SystemMessage(content=system),
            HumanMessage(content=user_prompt)
        ])

        return response.content

    except Exception:

        logger.error("Response generation failed")

        return (
            "Sorry, I'm having trouble responding "
            "right now. Could you try again?"
        )


# ==========================================
# UNDERSTAND CUSTOMER INTENT
# ==========================================

def understand_request(
    state,
    latest_message
):

    history = get_history(state)

    prompt = f"""
Analyze the customer's latest message using
the previous conversation for context.

Classify the intent:

general:
Greetings, introductions, casual conversations,
general knowledge, product enquiries, price
enquiries and technical questions.

incomplete:
The customer wants to rent a product,
but required rental information is missing.

rental:
The customer wants to book a rental
and all required information is available.

RULES:

- Understand spelling mistakes.
- Interpret "i phone" as "iphone".
- Interpret "play station 5" as "ps5".
- Interpret "dys" as "days".
- Remember previously provided customer names.
- Use the latest requested product.
- Never invent missing information.
- Quantity defaults to 1.
- If quantity is unknown, return 1.
- Do not treat previously completed bookings
  as new booking requests.
- Do not initiate bookings for price enquiries.
- Do not initiate bookings for general questions.
- Only classify as rental when the customer
  currently intends to rent a product.

Official catalogue:
{show_catalog()}

Previous conversation:
{history}

Latest customer message:
{latest_message}

Return ONLY a valid JSON object containing:

intent: general, rental, or incomplete
name: string or null
item: string or null
days: integer or null
quantity: integer or null

Do not return markdown or explanations.
"""

    try:

        extractor = llm.with_structured_output(
            RentalRequest,
            method="json_mode"
        )

        request = extractor.invoke(prompt)

        # Automatically replace null with 1
        if request.quantity is None:

            request.quantity = 1

        return request

    except Exception:

        # Keep internal warnings out of the terminal
        logger.error("Intent extraction failed")

        # Continue as a normal conversational AI
        return RentalRequest(
            intent="general",
            quantity=1
        )


# ==========================================
# STANDARD RESPONSE FORMAT
# ==========================================

def response_state(
    reply,
    incoming=None
):

    messages = []

    if incoming is not None:

        messages.append(incoming)

    messages.append(
        AIMessage(content=reply)
    )

    return {
        "message": "",
        "rental": None,
        "approved": False,
        "reply": reply,
        "messages": messages
    }


# ==========================================
# NODE 1: SALES AND SUPPORT AGENT
# ==========================================

def sales(state: RentalState):

    messages = state.get("messages", [])

    incoming = None

    # Support both old and new app.py
    if state.get("message"):

        latest_message = state["message"].strip()

        incoming = HumanMessage(
            content=latest_message
        )

    else:

        latest_message = ""

        for msg in reversed(messages):

            if isinstance(msg, HumanMessage):

                latest_message = msg.content

                break

    if not latest_message:

        return response_state(
            "Please enter a message."
        )

    # Understand the customer message
    request = understand_request(
        state,
        latest_message
    )

    # ======================================
    # GENERAL CONVERSATION
    # ======================================

    if request.intent == "general":

        reply = generate_response(
            state,
            latest_message,
            "Answer naturally and directly. "
            "Do not initiate or confirm a booking."
        )

        return response_state(
            reply,
            incoming
        )

    # ======================================
    # CHECK MISSING RENTAL DETAILS
    # ======================================

    missing = []

    if not request.name:

        missing.append("customer name")

    if not request.item:

        missing.append("product")

    if request.days is None:

        missing.append("rental duration")

    if request.intent == "incomplete" or missing:

        details = ", ".join(missing)

        if not details:
            details = "confirmation of rental intent"

        reply = generate_response(
            state,
            latest_message,
            "The customer is discussing a rental. "
            f"Missing information: {details}. "
            "Ask naturally for missing details. "
            "Do not repeat your introduction. "
            "Mention the correct rental price "
            "when relevant. "
            "Do not confirm a booking."
        )

        return response_state(
            reply,
            incoming
        )

    # ======================================
    # PREPARE VALIDATED RENTAL DRAFT
    # ======================================

    try:

        quantity = (
            request.quantity
            if request.quantity is not None
            else 1
        )

        draft = prepare_rental(
            request.name,
            request.item,
            request.days,
            quantity
        )

    except ValueError:

        reply = generate_response(
            state,
            latest_message,
            "The rental details are invalid. "
            "Only catalogue products are supported. "
            "Duration must be between 1 and 30 days. "
            "Quantity must be between 1 and 10. "
            "Help the customer correct the details."
        )

        return response_state(
            reply,
            incoming
        )

    except Exception:

        logger.error("Rental preparation failed")

        return response_state(
            "Sorry, I couldn't prepare your rental. "
            "Please try again.",
            incoming
        )

    # ======================================
    # SEND DRAFT FOR OWNER APPROVAL
    # ======================================

    reply = (
        f"Your rental request for "
        f"{draft['quantity']} x "
        f"{draft['item'].upper()} "
        f"for {draft['days']} days "
        f"totals Rs.{draft['total']}. "
        "Waiting for owner approval."
    )

    updates = []

    if incoming is not None:

        updates.append(incoming)

    updates.append(
        AIMessage(content=reply)
    )

    return {
        "message": "",
        "rental": draft,
        "approved": False,
        "reply": reply,
        "messages": updates
    }


# ==========================================
# NODE 2: HUMAN OWNER APPROVAL
# ==========================================

def owner_approval(state: RentalState):

    decision = interrupt({
        "question": "Approve this rental?",
        "rental": state["rental"]
    })

    approved = (
        str(decision).strip().lower()
        in ("yes", "y")
    )

    return {
        "approved": approved
    }


# ==========================================
# NODE 3: OPERATIONS AGENT
# ==========================================

def operations(state: RentalState):

    if state.get("approved") is not True:

        raise PermissionError(
            "Owner approval required."
        )

    rental = state.get("rental")

    if not rental:

        raise ValueError(
            "Rental draft is missing."
        )

    try:

        save_rental(
            rental,
            approved=True
        )

    except Exception:

        logger.error("Rental storage failed")

        return response_state(
            "Your rental was approved, but I couldn't "
            "verify that it was saved. Please contact "
            "the owner before trying again."
        )

    reply = (
        f"Great news, {rental['name']}! "
        "Your rental has been approved.\n\n"
        f"Product: {rental['item'].upper()}\n"
        f"Duration: {rental['days']} days\n"
        f"Quantity: {rental['quantity']}\n"
        f"Total: Rs.{rental['total']}\n\n"
        "Your booking has been successfully saved. "
        "Is there anything else I can help you with?"
    )

    return response_state(reply)


# ==========================================
# NODE 4: REJECT RENTAL
# ==========================================

def decline(state: RentalState):

    reply = (
        "I'm sorry, the owner has declined "
        "your rental request. "
        "No booking has been saved. "
        "Would you like to explore another product?"
    )

    return response_state(reply)


# ==========================================
# CONDITIONAL ROUTING
# ==========================================

def after_sales(state: RentalState):

    if state.get("rental"):

        return "owner_approval"

    return "end"


def after_approval(state: RentalState):

    if state.get("approved") is True:

        return "operations"

    return "decline"


# ==========================================
# BUILD LANGGRAPH WORKFLOW
# ==========================================

builder = StateGraph(RentalState)


# Register agents
builder.add_node(
    "sales",
    sales
)

builder.add_node(
    "owner_approval",
    owner_approval
)

builder.add_node(
    "operations",
    operations
)

builder.add_node(
    "decline",
    decline
)


# Start workflow
builder.add_edge(
    START,
    "sales"
)


# Sales routing
builder.add_conditional_edges(
    "sales",
    after_sales,
    {
        "owner_approval": "owner_approval",
        "end": END
    }
)


# Owner approval routing
builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)


# End workflow
builder.add_edge(
    "operations",
    END
)

builder.add_edge(
    "decline",
    END
)


# ==========================================
# CONVERSATION MEMORY AND CHECKPOINTS
# ==========================================

memory = InMemorySaver()


# Compile final graph
graph = builder.compile(
    checkpointer=memory
)
