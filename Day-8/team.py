
import logging

from typing import Literal, Optional
from typing_extensions import TypedDict
from pydantic import BaseModel

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.checkpoint.memory import InMemorySaver

from tools import llm

from agents import (
    sales,
    marketing,
    owner_approval,
    operations,
    decline
)

log = logging.getLogger("supervisor")


# ==========================================
# SHARED CONVERSATION STATE
# ==========================================

class TeamState(TypedDict, total=False):

    request_id: str
    role: str
    message: str

    history: list[dict]
    draft_booking: dict

    reply: str
    booking: Optional[dict]
    approved: bool

    invoice: str
    post: str
    next: str


# ==========================================
# SUPERVISOR DECISION MODEL
# ==========================================

class Decision(BaseModel):

    next: Literal[
        "sales",
        "marketing"
    ]

    reason: str


decider = llm.with_structured_output(
    Decision
)


# ==========================================
# INTELLIGENT SUPERVISOR
# ==========================================

def supervisor(state):

    message = state["message"]
    history = state.get("history", [])

    decision = decider.invoke(
        [
            {
                "role": "system",
                "content": """
You are the supervisor of TechGear Rentals AI.

Route each user message to the correct agent.

SALES:
- Greetings
- General conversations
- Product recommendations
- Rental prices
- FAQs
- Business hours
- Booking requests
- Booking modifications
- Booking cancellations
- Follow-up questions

MARKETING:
- Instagram captions
- Advertisements
- Promotional content
- Social media campaigns
- Hashtags
- Marketing strategy

Understand the conversation history.

Short messages such as "yes", "3 days",
"make it two" or "what about PS5" must
be interpreted in context.

Never route directly to operations.
Owner approval is handled by the workflow.
"""
            },
            *history,
            {
                "role": "user",
                "content": message
            }
        ]
    )

    log.info(
        "Routing to %s",
        decision.next
    )

    return {
        "next": decision.next
    }


# ==========================================
# CONDITIONAL ROUTING
# ==========================================

def route_supervisor(state):

    return state["next"]


def route_sales(state):

    if state.get("next") == "owner_approval":

        if state.get("booking"):
            return "owner_approval"

    return "FINISH"


def after_approval(state):

    if state.get("approved") is True:
        return "operations"

    return "decline"


# ==========================================
# CONVERSATION MEMORY
# ==========================================

def remember(state):

    history = list(
        state.get("history", [])
    )

    history.append(
        {
            "role": "user",
            "content": state["message"]
        }
    )

    history.append(
        {
            "role": "assistant",
            "content": state.get("reply", "")
        }
    )

    # Keep the latest 40 messages to limit context size.
    history = history[-40:]

    return {
        "history": history,
        "next": "FINISH"
    }


# ==========================================
# BUILD MULTI-AGENT GRAPH
# ==========================================

builder = StateGraph(TeamState)

builder.add_node(
    "supervisor",
    supervisor
)

builder.add_node(
    "sales",
    sales
)

builder.add_node(
    "marketing",
    marketing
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

builder.add_node(
    "remember",
    remember
)


# ==========================================
# WORKFLOW CONNECTIONS
# ==========================================

builder.add_edge(
    START,
    "supervisor"
)

builder.add_conditional_edges(
    "supervisor",
    route_supervisor,
    {
        "sales": "sales",
        "marketing": "marketing"
    }
)

builder.add_conditional_edges(
    "sales",
    route_sales,
    {
        "owner_approval": "owner_approval",
        "FINISH": "remember"
    }
)

builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

builder.add_edge(
    "marketing",
    "remember"
)

builder.add_edge(
    "operations",
    "remember"
)

builder.add_edge(
    "decline",
    "remember"
)

builder.add_edge(
    "remember",
    END
)


# ==========================================
# PERSISTENT SESSION CHECKPOINTER
# ==========================================

memory = InMemorySaver()

team = builder.compile(
    checkpointer=memory
)

log.info("TechGear multi-agent graph initialized")
