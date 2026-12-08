"""JDCOEM Smart Helpdesk FastAPI starter (CORE-301)."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="JDCOEM Smart Helpdesk API")
TICKETS: list[dict] = []


class TicketCreate(BaseModel):
    title: str
    description: str
    category: str = "general"


@app.get("/health")
def health():
    return {"status": "ok", "tickets_count": len(TICKETS)}


@app.get("/tickets")
def list_tickets():
    return {"tickets": TICKETS}


@app.post("/tickets", status_code=201)
def create_ticket(payload: TicketCreate):
    tid = len(TICKETS) + 1
    item = {"id": tid, **payload.model_dump(), "status": "open"}
    TICKETS.append(item)
    return item
