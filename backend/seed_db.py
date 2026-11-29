import json
import os
import sqlite3

STORAGE_DIR = "c:/Users/Prajw/cineai/storage"
DB_PATH = "smartcut.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Ensure Project 1
cursor.execute("SELECT id FROM projects WHERE id = 1")
if not cursor.fetchone():
    cursor.execute("""
        INSERT INTO projects (id, name, description, status, settings)
        VALUES (1, 'The Perimeter', 'Sci-fi short film set in an abandoned outpost.', 'active', '{"aspect_ratio": "2.39:1", "target_fps": 24}')
    """)
    print("Created project 1")

# Ensure Scene 1
cursor.execute("SELECT id FROM scenes WHERE id = 1")
if not cursor.fetchone():
    cursor.execute("""
        INSERT INTO scenes (id, project_id, number, name, description)
        VALUES (1, 1, 1, 'Abandoned Warehouse', 'Marcus arrives at the rendezvous point.')
    """)
    print("Created scene 1")

# Load takes_final.json
with open("../takes_final.json", encoding="utf-16") as f:
    raw = json.load(f)

items = raw.get("value", raw) if isinstance(raw, dict) else raw

inserted_files = set()

for item in items:
    t_id = item["id"]
    file_name = item.get("file_name", "")
    inserted_files.add(file_name)
    file_path = os.path.join(STORAGE_DIR, file_name)
    file_size = item.get("file_size", 0)
    duration = item.get("duration", 0.0)
    conf = item.get("confidence_score", 70.0)
    ai_meta = json.dumps(item.get("ai_metadata", {}))
    ai_reason = json.dumps(item.get("ai_reasoning", {}))
    is_acc = item.get("is_accepted", "pending")
    notes = item.get("editor_notes", None)
    
    cursor.execute("""
        INSERT OR REPLACE INTO takes 
        (id, scene_id, number, file_path, file_name, file_size, duration, confidence_score, ai_metadata, ai_reasoning, is_accepted, editor_notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (t_id, 1, item.get("number", 1), file_path, file_name, file_size, duration, conf, ai_meta, ai_reason, is_acc, notes))
    print(f"Added take {t_id}: {file_name}")

# Also check storage folder for any additional videos
storage_files = [f for f in os.listdir(STORAGE_DIR) if f.endswith(".mp4")]
next_id = max([i["id"] for i in items]) + 1

for sf in storage_files:
    if sf not in inserted_files:
        fp = os.path.join(STORAGE_DIR, sf)
        fsize = os.path.getsize(fp) if os.path.exists(fp) else 0
        emotion = "joy" if "abc" in sf.lower() else "thoughtful"
        meta = {
            "cv": {
                "duration": 20.0,
                "objects": ["actor", "camera"],
                "technical_score": 75.0,
                "video_description": f"Cinematic take of {sf}."
            },
            "audio": {
                "transcript": f"Dialogue and ambient sound for {sf}",
                "quality_score": 80.0
            },
            "score_breakdown": {
                "technical": 75.0,
                "audio": 80.0,
                "script": 85.0,
                "performance": 80.0
            },
            "emotion": emotion
        }
        reason = {
            "cv": "Clean visual capture with stable framing.",
            "audio": "Clear audio dialogue without clipping.",
            "summary": "Solid take with high fidelity."
        }
        cursor.execute("""
            INSERT OR REPLACE INTO takes 
            (id, scene_id, number, file_path, file_name, file_size, duration, confidence_score, ai_metadata, ai_reasoning, is_accepted, editor_notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (next_id, 1, 1, fp, sf, fsize, 20.0, 78.0, json.dumps(meta), json.dumps(reason), "pending", None))
        print(f"Added additional take {next_id}: {sf}")
        next_id += 1

conn.commit()
conn.close()
print("Database successfully seeded!")
