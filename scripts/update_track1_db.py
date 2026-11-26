"""
Update Track 1 (SWE) modules in the SQLite database with new titles, descriptions,
learning outcomes, exercise instructions, evidence requirements, tools, courses, and roadmaps.
"""
import json
from app.database import SessionLocal
from app.models import Module
from app.data.module_roadmaps import MODULE_ROADMAPS
from scripts.seed_comprehensive_curriculum import MODULES
from scripts.seed_track_roles_and_tools import MODULE_ENRICHMENTS

SWE_IDS = {"mod-swe-01", "mod-swe-02", "mod-swe-03", "mod-swe-04", "mod-swe-05", "mod-swe-06"}

def update_track1_in_db():
    db = SessionLocal()
    curriculum_map = {m["id"]: m for m in MODULES if m["id"] in SWE_IDS}
    
    updated_count = 0
    for mod_id in SWE_IDS:
        mod = db.query(Module).filter(Module.id == mod_id).first()
        if not mod:
            print(f"⚠️ Module {mod_id} not found in database!")
            continue
        
        c_data = curriculum_map.get(mod_id, {})
        enrich = MODULE_ENRICHMENTS.get(mod_id, {})
        rm_data = MODULE_ROADMAPS.get(mod_id, {})
        
        if c_data:
            mod.title = c_data["title"]
            mod.description = c_data["description"]
            mod.learning_outcomes = c_data["learning_outcomes"]
            mod.exercise_instructions = c_data["exercise_instructions"]
            mod.evidence_requirements = c_data["evidence_requirements"]
            mod.resource_links = json.dumps(c_data.get("resource_links", []))
            
        if enrich:
            mod.curated_courses = json.dumps(enrich.get("curated_courses", []))
            mod.role_skills = json.dumps(enrich.get("role_skills", []))
            mod.ai_tools = json.dumps(enrich.get("ai_tools", []))
            
        if rm_data:
            mod.roadmap_json = json.dumps(rm_data)
            
        updated_count += 1
        print(f"✅ Updated {mod.code}: {mod.title}")
        
    db.commit()
    db.close()
    print(f"\n🎉 Successfully updated {updated_count} Track 1 modules in database.")

if __name__ == "__main__":
    update_track1_in_db()
