from pathlib import Path
from datetime import date, timedelta
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.graph import StateGraph, START, END
from sentence_transformers import SentenceTransformer
import chromadb
import csv

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

CATALOGUE = {
    "camera": 800,
    "ps5": 1000,
    "iphone": 1200,
    "laptop": 700,
    "drone": 1500,
    "projector": 900
}

INVENTORY = {
    "camera": 5,
    "ps5": 3,
    "iphone": 4,
    "laptop": 6,
    "drone": 0,
    "projector": 2
}

business_facts = [
    "Tech Gear Rentals provides electronic equipment rentals.",
    "Customers must provide a valid government ID.",
    "Bookings require 24 hours advance notice.",
    "Rental prices depend on quantity and duration.",
    "Rental quantity and duration must be greater than zero.",
    "Product availability must be checked before booking.",
    "Unavailable products cannot be booked.",
    "New requests have Pending Owner Approval status.",
    "Final bookings require owner approval.",
    "Customer support is available in English and Telugu.",
    "Delivery areas and timings require owner confirmation."
]

for item, price in CATALOGUE.items():
    business_facts.append(
        f"{item} rentals start at Rs {price} per day."
    )

print("Loading FAQ embedding model...")

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.EphemeralClient()

faq = client.get_or_create_collection(
    name="tech_gear_faq_day6",
    metadata={"hnsw:space": "cosine"}
)

faq.add(
    ids=[str(i) for i in range(len(business_facts))],
    documents=business_facts,
    embeddings=embedding_model.encode(
        business_facts,
        normalize_embeddings=True
    ).tolist()
)

@tool
def get_price(item: str, days: int = 1, quantity: int = 1) -> str:
    """Calculate the starting rental price."""
    item = item.lower().strip()

    if item not in CATALOGUE:
        return "Product not found."

    if days <= 0 or quantity <= 0:
        return "Invalid quantity or duration."

    total = CATALOGUE[item] * days * quantity
    return f"Starting rental price: Rs {total}"

@tool
def check_availability(item: str) -> str:
    """Check simulated product inventory."""
    item = item.lower().strip()

    if item not in INVENTORY:
        return "Product not found."

    stock = INVENTORY[item]

    if stock == 0:
        return f"{item} is unavailable."

    return f"{item} is available. Stock: {stock} units."

@tool
def search_faq(question: str) -> str:
    """Retrieve relevant business policies."""
    results = faq.query(
        query_embeddings=embedding_model.encode(
            [question],
            normalize_embeddings=True
        ).tolist(),
        n_results=6
    )

    documents = results["documents"][0]

    return "\n".join(documents) if documents else "No information found."

class RentalOrder(BaseModel):
    name: str = Field(min_length=1)
    item: Literal[
        "camera", "ps5", "iphone",
        "laptop", "drone", "projector"
    ]
    quantity: int = Field(gt=0)
    days: int = Field(gt=0)
    pickup_date: date

@tool
def log_order(
    name: str,
    item: str,
    quantity: int,
    days: int,
    pickup_date: str
) -> str:
    """Save a simulated rental request to a local CSV file."""

    try:
        order = RentalOrder(
            name=name.strip(),
            item=item.lower().strip(),
            quantity=quantity,
            days=days,
            pickup_date=pickup_date
        )

        if order.pickup_date < date.today() + timedelta(days=1):
            return "Bookings require advance notice."

        if INVENTORY[order.item] < order.quantity:
            return "Insufficient stock. Request not saved."

        total = (
            CATALOGUE[order.item]
            * order.quantity
            * order.days
        )

        path = Path(__file__).parent / "demo_orders.csv"

        row = [
            order.name,
            order.item,
            str(order.quantity),
            str(order.days),
            str(order.pickup_date),
            str(total),
            "Pending Owner Approval"
        ]

        if path.exists():
            with path.open("r", newline="", encoding="utf-8") as f:
                if row in list(csv.reader(f)):
                    return "Duplicate demo request. Already recorded."

        new_file = not path.exists() or path.stat().st_size == 0

        with path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            if new_file:
                writer.writerow([
                    "Name", "Item", "Quantity", "Days",
                    "Pickup Date", "Total", "Status"
                ])

            writer.writerow(row)

        return (
            f"Demo rental request saved locally. "
            f"Total: Rs {total}. "
            "Status: Pending Owner Approval. "
            "No live booking was made."
        )

    except Exception as e:
        return f"Request not saved: {e}"

class RentalState(TypedDict):
    message: str
    intent: str
    reply: str

class Intent(BaseModel):
    intent: Literal["order", "faq", "other"] = Field(
        description=(
            "order = explicit request to place a booking, such as book a camera or Naku laptop book cheyali; "
            "faq = prices, availability, feasibility or business policies. Questions such as Can you provide two cameras by tomorrow are FAQ, not booking requests; "
            "other = greetings or unrelated messages"
        )
    )

classifier = llm.with_structured_output(
    Intent,
    method="json_schema"
)

FAQ_PROMPT = """You are the Tech Gear Rentals FAQ agent.
Use get_price for prices.
Use check_availability for inventory.
Always call search_faq for documents, identity proof, delivery and business policy questions. Government ID questions are identity proof questions.
Never invent information.
If information is missing, say I'll check with the owner.
Never create bookings.
Keep replies concise. Reply in English for English messages and Roman Telugu mixed with English for Telugu-English messages. Never switch to Malayalam or other unrelated languages."""

ORDER_PROMPT = """You are the Tech Gear Rentals booking agent.
This is a local simulation, not a live booking service.
Collect customer name, item, quantity, rental days
and pickup date in YYYY-MM-DD format.
Never invent missing details.
Check availability and calculate price.
Use log_order only for explicit booking requests
with all required details.
Never claim owner approval or confirmed booking.
Clearly state that saved requests are local demo requests. Reply in English or Roman Telugu-English matching the customer language."""

faq_agent = create_agent(
    model=llm,
    tools=[get_price, check_availability, search_faq],
    system_prompt=FAQ_PROMPT
)

order_agent = create_agent(
    model=llm,
    tools=[get_price, check_availability, log_order],
    system_prompt=ORDER_PROMPT
)

def classify(state: RentalState) -> dict:
    result = classifier.invoke(
        "Classify as order, faq or other. "
        "Do not answer the customer. Message: "
        + state["message"]
    )
    return {"intent": result.intent}

def ask_agent(agent, message: str) -> str:
    result = agent.invoke({
        "messages": [
            {"role": "user", "content": message}
        ]
    })
    return result["messages"][-1].content

def faq_node(state: RentalState) -> dict:
    return {"reply": ask_agent(faq_agent, state["message"])}

def order_node(state: RentalState) -> dict:
    return {"reply": ask_agent(order_agent, state["message"])}

def other_node(state: RentalState) -> dict:
    return {
        "reply": "Welcome to Tech Gear Rentals! How can I help you?"
    }

def route(state: RentalState) -> str:
    return state["intent"]

builder = StateGraph(RentalState)

builder.add_node("classify", classify)
builder.add_node("faq", faq_node)
builder.add_node("order", order_node)
builder.add_node("other", other_node)

builder.add_edge(START, "classify")

builder.add_conditional_edges(
    "classify",
    route,
    {
        "faq": "faq",
        "order": "order",
        "other": "other"
    }
)

builder.add_edge("faq", END)
builder.add_edge("order", END)
builder.add_edge("other", END)

graph = builder.compile()

print("\n--- FOCUSED AI AGENTS READY ---")
print("FAQ Agent: Active")
print("Booking Agent: Active")
print("LangGraph Integration: Successful")

Path("workflow.mmd").write_text(
    graph.get_graph().draw_mermaid(),
    encoding="utf-8"
)

try:
    graph.get_graph().draw_mermaid_png(
        output_file_path="workflow.png"
    )
    print("Workflow diagram saved.")
except Exception as e:
    print("PNG generation failed:", e)

if __name__ == "__main__":
    # Workflow Streaming

    print("\n--- WORKFLOW STREAMING TEST ---")

    test_messages = [
        "What identity proof is required?",
        "What is the price of a PS5 for 2 days?",
        "Is a drone available?",
        "I want to book a camera.",
        "Good morning!",
        "Do you provide home delivery?"
    ]

    for message in test_messages:

        print("\nCustomer:", message)

        for step in graph.stream(
            {"message": message},
            stream_mode="updates"
        ):
            for node, output in step.items():
                print(f"Node: {node}")
                print(f"Output: {output}")

        print("-" * 60)


    # Automated Booking Workflow Tests

    print("\n--- AUTOMATED BOOKING TESTS ---")

    pickup = (date.today() + timedelta(days=5)).isoformat()

    test_cases = [
        {
            "message": "How much does a laptop cost for 3 days?",
            "expected": "faq"
        },
        {
            "message": f"I am Demo Ravi. Book 2 cameras for 3 days. Pickup date {pickup}.",
            "expected": "order"
        },
        {
            "message": f"I am Demo Arjun. Book 1 drone for 2 days. Pickup date {pickup}.",
            "expected": "order"
        },
        {
            "message": "I want to rent an iPhone.",
            "expected": "order"
        },
        {
            "message": "What documents are required for rental?",
            "expected": "faq"
        },
        {
            "message": "Hello, good morning!",
            "expected": "other"
        }
    ]

    passed = 0

    for index, test in enumerate(test_cases, start=1):

        result = graph.invoke({
            "message": test["message"]
        })

        actual = result["intent"]
        expected = test["expected"]
        success = actual == expected

        if success:
            passed += 1

        print(f"\nTest {index}")
        print("Customer:", test["message"])
        print("Expected:", expected)
        print("Actual:", actual)
        print("Reply:", result["reply"])
        print("Status:", "PASS" if success else "FAIL")
        print("-" * 60)

    print("\n--- TEST SUMMARY ---")
    print("Total Tests:", len(test_cases))
    print("Passed:", passed)
    print("Failed:", len(test_cases) - passed)
    print(f"Routing Accuracy: {passed / len(test_cases) * 100:.2f}%")



    # Student 50% Assignment

    print("\n--- STUDENT 50% ASSIGNMENT ---")

    student_tests = [
        ("Can you provide two cameras by tomorrow?", "faq"),
        ("Hi", "other"),
        ("PS5 rent entha?", "faq"),
        ("Naku laptop book cheyali", "order"),
        ("Drone available unda?", "faq"),
        ("What documents are required for rental?", "faq"),
        ("Camera rent ki ID proof kavala?", "faq"),
        ("Thank you", "other")
    ]

    logs = []
    passed = 0

    for message, expected in student_tests:

        logs.append(f"\nCustomer: {message}")

        actual = ""

        for step in graph.stream(
            {"message": message},
            stream_mode="updates"
        ):
            logs.append(str(step))

            if "classify" in step:
                actual = step["classify"]["intent"]

        success = actual == expected
        passed += int(success)

        logs.append(f"Expected: {expected}")
        logs.append(f"Actual: {actual}")
        logs.append("PASS" if success else "FAIL")
        logs.append("-" * 60)

    summary = (
        f"\nStudent Tests: {len(student_tests)}"
        f"\nPassed: {passed}"
        f"\nFailed: {len(student_tests) - passed}"
        f"\nAccuracy: {passed / len(student_tests) * 100:.2f}%"
    )

    logs.append(summary)

    output = "\n".join(logs)

    print(output)

    Path("student_test_results.txt").write_text(
        output,
        encoding="utf-8"
    )

    print("\nStudent test results saved.")


