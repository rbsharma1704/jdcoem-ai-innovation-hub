import uuid
RUNS = {}

def start_waiver_run(student_id: str, amount_inr: float) -> dict:
    run_id = str(uuid.uuid4())
    status = "awaiting_approval" if amount_inr > 2000 else "auto_approved"
    RUNS[run_id] = {"student_id": student_id, "amount_inr": amount_inr, "status": status}
    return {"run_id": run_id, **RUNS[run_id]}

def approve_run(run_id: str, approved: bool) -> dict:
    run = RUNS[run_id]
    run["status"] = "completed" if approved else "rejected"
    return run
