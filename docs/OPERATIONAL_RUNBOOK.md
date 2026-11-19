# AI Innovation Hub — Operational Runbook & Maintenance Guide

## 1. System Overview & Technology Stack
- **Backend / API Framework:** Python 3.9+ with FastAPI & Uvicorn.
- **Relational Persistence:** SQLite (development / test default) with automatic zero-friction fallback, fully compatible with production PostgreSQL.
- **Frontend Layer:** Responsive, mobile-first Web UI (WCAG 2.2 AA compliant, vanilla HTML5 / CSS3 / ES6, zero node runtime dependency).
- **Integrations:** Moodle REST Web Services Mock Adapter and Local AI Provider Interface.

---

## 2. Local Setup & Execution Guide

### Prerequisites
- Python 3.9+ (`python3 --version`)
- Standard virtual environment (`python3 -m venv .venv`)

### Quick Start
```bash
# 1. Activate virtual environment
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Initialize & Seed Database (automatically runs on startup, or manually):
python3 -m app.seed_data

# 4. Start the Application Server:
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Accessing the Platform
- **Responsive Web Portal:** Open [http://localhost:8000](http://localhost:8000)
- **Interactive OpenAPI Documentation (Swagger UI):** Open [http://localhost:8000/docs](http://localhost:8000/docs)
- **Alternative ReDoc Documentation:** Open [http://localhost:8000/redoc](http://localhost:8000/redoc)

### Running Automated Test Suites
```bash
source .venv/bin/activate
PYTHONPATH=. pytest -v
```

---

## 3. Database Management & Backups
- **Development Database File:** `./ai_hub.db`
- **Backup Procedure:**
  ```bash
  # Cold backup for SQLite:
  sqlite3 ai_hub.db ".backup 'ai_hub_backup_$(date +%Y%m%d_%H%M%S).sq3'"
  
  # For PostgreSQL production deployments:
  pg_dump -U ai_hub_user -h localhost -d ai_hub_db -F c -b -v -f "ai_hub_backup_$(date +%Y%m%d).dump"
  ```
- **Restore Verification:**
  Always restore into a temporary database and verify user and project row counts before cutover.

---

## 4. Student Club Annual Handover Checklist
1. **Roster Transition:** The Club Lead coordinates handover with the incoming student team leads.
2. **Task Board Audit:** Review `/api/v1/club/tasks` to ensure all pending SIH leads and peer support hours are documented.
3. **Data Boundary Verification:** Re-verify that club members have no access to confidential student grades, private evidence files, or disciplinary notes.
4. **Knowledge Base Documentation:** Update repository links and Ollama setup guides.

---

## 5. Security & Incident Escalation Runbook
- **Malicious Upload / Script Execution:**
  - Files are uploaded to `./uploads/` with randomized SHA-256 prefixes.
  - Executable binaries (`.exe`, `.bat`, `.sh`, `.cmd`) are automatically quarantined (`scan_status: "quarantined"`).
  - Code execution on the web server or Moodle server is strictly prohibited.
- **Insecurity Direct Object Access (IDOR):**
  - All endpoints enforce ownership (`student_id == current_user.id`) or require explicit staff roles (`FACULTY_ASSESSOR`, `DEPARTMENT_VALIDATOR`, `TIL_ADMIN`).
- **Escalation Path:**
  1. Infrastructure / Host incidents: IT Security Officer (`usr-sec-01`).
  2. Academic disputes / Assessment appeals: Dean Academic Affairs (`usr-aca-01`).
  3. Platform bugs / Pilot operations: TIL Administrator (`usr-til-01`).
