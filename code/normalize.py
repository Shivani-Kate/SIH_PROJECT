# code/normalize.py
import os, json
import dateparser
from rapidfuzz import process, fuzz

BASE = os.path.dirname(__file__)
RES = os.path.join(BASE, "resources")
with open(os.path.join(RES, "students.json"), encoding="utf-8") as f:
    STUDENTS = json.load(f)
with open(os.path.join(RES, "subjects.json"), encoding="utf-8") as f:
    SUBJECTS = json.load(f)

def normalize_date(text):
    """Return YYYY-MM-DD or None"""
    if not text:
        return None
    dt = dateparser.parse(str(text), languages=["en", "hi", "es"])
    return dt.strftime("%Y-%m-%d") if dt else None

def normalize_student(name, score_cutoff=75):
    if not name:
        return None
    # fuzzy match: choose best candidate from STUDENTS
    match = process.extractOne(str(name), STUDENTS, scorer=fuzz.WRatio)
    if match and match[1] >= score_cutoff:
        return match[0]
    return None

def normalize_subject(text, score_cutoff=70):
    if not text:
        return None
    match = process.extractOne(str(text), SUBJECTS, scorer=fuzz.token_sort_ratio)
    if match and match[1] >= score_cutoff:
        return match[0]
    return None
