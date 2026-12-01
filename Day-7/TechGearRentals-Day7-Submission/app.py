
from uuid import uuid4
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from graph import graph


def main():

    config = {
        "configurable": {
            "thread_id": str(uuid4())
        }
    }

    print("=" * 60)
    print("TECH GEAR AI - VERSION 2.0")
    print("Conversational AI with Memory")
    print("=" * 60)
    print("Type 'exit' to quit.")
    print("Type 'new' to reset conversation.")

    while True:

        message = input("\nYou: ").strip()

        if not message:
            continue

        if message.lower() in ("exit", "quit"):
            print("Tech Gear AI: Goodbye!")
            break

        if message.lower() == "new":
            config = {
                "configurable": {
                    "thread_id": str(uuid4())
                }
            }

            print("New conversation started.")
            continue

        try:

            result = graph.invoke(
                {
                    "messages": [
                        HumanMessage(content=message)
                    ]
                },
                config=config
            )

            if result.get("__interrupt__"):

                approval = result["__interrupt__"][0].value
                rental = approval["rental"]

                print("\n--- OWNER APPROVAL ---")

                for key, value in rental.items():
                    print(f"{key}: {value}")

                while True:

                    decision = input(
                        "\nOwner approval (yes/no): "
                    ).strip().lower()

                    if decision in ("yes", "no"):
                        break

                result = graph.invoke(
                    Command(resume=decision),
                    config=config
                )

            print(
                "\nTech Gear AI:",
                result.get("reply", "No response.")
            )

        except Exception as error:
            print("\nError:", error)


if __name__ == "__main__":
    main()
