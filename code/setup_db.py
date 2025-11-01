# code/setup_db.py
import sqlite3
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
DB   = BASE / "college.db"

# Connect (creates DB if not exists)
conn = sqlite3.connect(DB)

# ---- Create attendance table ----
df_att = pd.read_csv(DATA / "attendance.csv")
conn.execute("DROP TABLE IF EXISTS attendance")
conn.execute("""
CREATE TABLE attendance (
    roll_no TEXT PRIMARY KEY,
    name TEXT,
    overall_percentage REAL,
    detention_status TEXT
)""")
df_att.to_sql("attendance", conn, if_exists="append", index=False)

# ---- Create timetable table ----
df_time = pd.read_csv(DATA / "timetable.csv")
conn.execute("DROP TABLE IF EXISTS timetable")
conn.execute("""
CREATE TABLE timetable (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day TEXT,
    time TEXT,
    subject TEXT,
    faculty TEXT,
    room TEXT
)""")
df_time.to_sql("timetable", conn, if_exists="append", index=False)

conn.commit()
conn.close()

print("✅ Imported data into college.db")
