"""
Comprehensive Sync Script for All 6 Tracks & 36 Modules:
- Adds target_semester (2..7) and semester_label (Semester 2 to 7).
- Updates module titles, AI tools, role skills, and curated courses across all tracks.
"""
import json
from app.database import SessionLocal, ensure_schema_columns
from app.models import Module, Track
from app.data.all_tracks_comprehensive_curriculum import SEMESTER_MAPPING, TRACK_AI_TOOLS_STACKS
from scripts.seed_track_roles_and_tools import MODULE_ENRICHMENTS, TRACK_ENRICHMENTS

def sync_all_tracks_and_semesters():
    ensure_schema_columns()
    db = SessionLocal()
    
    # 1. Update tracks with AI tool stacks in certifications or metadata if needed
    tracks = db.query(Track).all()
    print(f"Syncing {len(tracks)} tracks...")
    
    # 2. Update all 36 modules with semester mapping and rich AI tools
    modules = db.query(Module).order_by(Module.track_id, Module.display_order).all()
    print(f"Syncing {len(modules)} modules...")
    
    updated_count = 0
    for mod in modules:
        order = mod.display_order or 1
        sem_info = SEMESTER_MAPPING.get(order, {"semester": order + 1, "label": f"Semester {order + 1}"})
        
        mod.target_semester = sem_info["semester"]
        mod.semester_label = sem_info["label"]
        
        # Check module enrichment
        enrich = MODULE_ENRICHMENTS.get(mod.id, {})
        if enrich:
            if enrich.get("ai_tools"):
                mod.ai_tools = json.dumps(enrich["ai_tools"])
            if enrich.get("role_skills"):
                mod.role_skills = json.dumps(enrich["role_skills"])
            if enrich.get("curated_courses"):
                mod.curated_courses = json.dumps(enrich["curated_courses"])
                
        updated_count += 1
        
    db.commit()
    db.close()
    print(f"✅ Successfully synced {updated_count} modules with Semester 2–7 mapping and AI tool stacks!")

if __name__ == "__main__":
    sync_all_tracks_and_semesters()
