
import logging
import uuid

from pathlib import Path
from langgraph.types import Command
from langgraph.errors import GraphRecursionError


# ==========================================
# APPLICATION LOGGING
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    ),
    handlers=[
        logging.FileHandler(
            BASE_DIR / "debug.log",
            encoding="utf-8"
        )
    ]
)

from team import team

log = logging.getLogger("app")


# ==========================================
# SESSION CONFIGURATION
# ==========================================

def create_session():

    return {
        "configurable": {
            "thread_id": uuid.uuid4().hex
        },
        "recursion_limit": 15
    }


# ==========================================
# PROCESS USER MESSAGE
# ==========================================

def run_request(message, config):

    state = {
        "request_id": uuid.uuid4().hex,
        "message": message,
        "role": "customer",
        "reply": "",
        "booking": None,
        "approved": False,
        "invoice": "",
        "post": ""
    }

    try:

        result = team.invoke(
            state,
            config=config
        )

        while result.get("__interrupt__"):

            pending = result[
                "__interrupt__"
            ][0].value

            booking = pending["booking"]

            print(
                "\nTechGear AI:",
                result.get("reply", "")
            )

            print("\n" + "=" * 50)
            print("        OWNER APPROVAL REQUIRED")
            print("=" * 50)

            print(
                f"Customer : {booking['name']}"
            )

            print(
                f"Product  : {booking['item']}"
            )

            print(
                f"Days     : {booking['days']}"
            )

            print(
                f"Quantity : {booking['quantity']}"
            )

            print(
                f"Total    : Rs {booking['total']}"
            )

            print("=" * 50)

            while True:

                decision = input(
                    "Owner decision (yes/no): "
                ).strip().lower()

                if decision in (
                    "yes",
                    "y",
                    "no",
                    "n"
                ):
                    break

                print("Please enter yes or no.")

            result = team.invoke(
                Command(resume=decision),
                config=config
            )

        reply = result.get(
            "reply",
            "How else can I help you?"
        )

        print(f"\nTechGear AI: {reply}")

    except GraphRecursionError:

        log.warning("Graph recursion limit reached")

        print(
            "\nTechGear AI: I couldn't complete "
            "that request. Could you rephrase it?"
        )

    except Exception as error:

        log.error(
            "Request failed: %s",
            type(error).__name__
        )

        print(
            "\nTechGear AI: Something went wrong."
        )

        print(
            f"Error type: {type(error).__name__}"
        )

        print(
            "Please try again or start a new session."
        )


# ==========================================
# DISPLAY CONVERSATION HISTORY
# ==========================================

def show_history(config):

    snapshot = team.get_state(config)

    history = snapshot.values.get(
        "history",
        []
    )

    if not history:

        print("\nNo conversation history yet.")
        return

    print("\n--- CONVERSATION HISTORY ---")

    for message in history:

        role = (
            "You"
            if message["role"] == "user"
            else "TechGear AI"
        )

        print(
            f"\n{role}: {message['content']}"
        )


# ==========================================
# CONTINUOUS CHAT INTERFACE
# ==========================================

def main():

    config = create_session()

    print("=" * 60)
    print("              TECHGEAR RENTALS AI")
    print("        VERSION 3.0 - CONVERSATIONAL AI")
    print("=" * 60)

    print("Powered by Groq, LangChain and LangGraph")
    print("Context-aware multi-agent assistant")
    print("Conversation memory enabled")

    print("\nCommands:")
    print("/help    - Show available commands")
    print("/history - View conversation history")
    print("/new     - Start a new conversation")
    print("/exit    - Close the application")

    print("=" * 60)

    print(
        "\nTechGear AI: Hello! Welcome to "
        "TechGear Rentals. How can I help you today?"
    )

    while True:

        try:

            message = input(
                "\nYou: "
            ).strip()

        except (KeyboardInterrupt, EOFError):

            print("\nGoodbye!")
            break

        if not message:
            continue

        command = message.lower()

        if command in (
            "/exit",
            "exit",
            "quit"
        ):

            print(
                "\nTechGear AI: Thank you for visiting "
                "TechGear Rentals. Have a great day!"
            )

            break

        if command == "/new":

            config = create_session()

            print(
                "\nTechGear AI: A new conversation "
                "has been started. How can I help?"
            )

            continue

        if command == "/history":

            show_history(config)
            continue

        if command == "/help":

            print("\nAvailable commands:")
            print("/history - Conversation history")
            print("/new     - Reset conversation")
            print("/exit    - Close application")

            continue

        run_request(
            message,
            config
        )


if __name__ == "__main__":
    main()
