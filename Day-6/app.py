from pathlib import Path
import csv

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from task import graph, CATALOGUE, INVENTORY

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Tech Gear Rentals AI",
    description="Day 6 LangGraph Multi-Agent Workflow",
    version="1.0.0"
)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "frontend"),
    name="static"
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@app.get("/")
def home():
    return FileResponse(
        BASE_DIR / "frontend" / "index.html"
    )


@app.get("/api/health")
def health():
    return {
        "status": "online",
        "project": "Tech Gear Rentals",
        "mode": "simulation",
        "agents": 2
    }


@app.post("/api/chat")
def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    trace = []
    intent = ""
    reply = ""

    try:
        for step in graph.stream(
            {"message": message},
            stream_mode="updates"
        ):
            for node, output in step.items():

                trace.append({
                    "node": node,
                    "output": output
                })

                if "intent" in output:
                    intent = output["intent"]

                if "reply" in output:
                    reply = output["reply"]

        return {
            "message": message,
            "intent": intent,
            "reply": reply,
            "trace": trace,
            "mode": "simulation"
        }

    except Exception as error:
        print("Workflow error:", type(error).__name__)

        raise HTTPException(
            status_code=500,
            detail="AI workflow execution failed."
        )


@app.get("/api/products")
def products():
    return [
        {
            "name": item,
            "price_per_day": price,
            "stock": INVENTORY[item],
            "available": INVENTORY[item] > 0
        }
        for item, price in CATALOGUE.items()
    ]


@app.get("/api/orders")
def orders():

    path = BASE_DIR / "demo_orders.csv"

    if not path.exists():
        return []

    with path.open(
        "r",
        newline="",
        encoding="utf-8"
    ) as file:
        return list(csv.DictReader(file))


@app.get("/api/workflow")
def workflow():
    return FileResponse(
        BASE_DIR / "workflow.png",
        media_type="image/png"
    )


@app.get("/api/test-results")
def test_results():

    path = BASE_DIR / "student_test_results.txt"

    if not path.exists():
        return {"results": ""}

    return {
        "results": path.read_text(encoding="utf-8")
    }
