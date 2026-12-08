"""Safe read-only FastMCP server starter for Campus Project Hub (SWE-FS-601)."""
import sqlite3
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("jdcoem-campus-hub")

SAMPLE_PROJECTS = [
    {"id": 1, "code": "FS-01", "title": "CampusMart Analytics Portal", "track": "Full Stack"},
    {"id": 2, "code": "QA-02", "title": "Helpdesk API Contract Fuzzing", "track": "Testing QA"},
    {"id": 3, "code": "IOT-03", "title": "Motor Vibration TinyML Monitor", "track": "Embedded IoT"},
]


@mcp.tool()
def search_projects(keyword: str) -> list[dict]:
    """Search campus projects safely by title or track keyword (max 60 chars)."""
    clean = (keyword or "").strip().lower()[:60]
    if not clean:
        return SAMPLE_PROJECTS
    return [p for p in SAMPLE_PROJECTS if clean in p["title"].lower() or clean in p["track"].lower()]


@mcp.resource("campus://tracks/summary")
def tracks_summary() -> str:
    return "Track 1 covers Full Stack, AI QA Testing, Networking/Cloud, and Embedded IoT."
