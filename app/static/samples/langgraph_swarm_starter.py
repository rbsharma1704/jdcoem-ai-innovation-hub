from typing import TypedDict

class GrievanceState(TypedDict):
    ticket_text: str
    category: str
    steps: int
    escalate_human: bool

def route_step(state: GrievanceState) -> GrievanceState:
    if state["steps"] >= 4:
        return {**state, "escalate_human": True}
    txt = state["ticket_text"].lower()
    cat = "HOSTEL" if "wifi" in txt or "room" in txt else "FEES"
    return {**state, "category": cat, "steps": state["steps"] + 1}

if __name__ == "__main__":
    print(route_step({"ticket_text": "Hostel B wifi router blinking red", "category": "", "steps": 0, "escalate_human": False}))
