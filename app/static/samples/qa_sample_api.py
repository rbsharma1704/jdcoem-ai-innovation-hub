"""Sample Helpdesk API with subtle crash & schema bugs for QA fuzzing/load checks (SWE-QA-601)."""
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI(title="QA Practice Helpdesk API")
ITEMS = {1: {"id": 1, "owner": "std-1", "title": "Wi-Fi slow", "qty": 1}}


class ItemCreate(BaseModel):
    title: str
    qty: int


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/items/{item_id}")
def get_item(item_id: int, x_user_id: str | None = Header(default=None)):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Login token required")
    row = ITEMS.get(item_id)
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    # Intentional bug for QA IDOR check: forgot owner check (allow std-2 to view std-1 row!)
    return row


@app.post("/items")
def add_item(payload: ItemCreate):
    # Intentional fuzz bug: returns 500 ZeroDivisionError when qty == 0!
    per_unit = 100 // payload.qty
    return {"title": payload.title, "per_unit": per_unit}
