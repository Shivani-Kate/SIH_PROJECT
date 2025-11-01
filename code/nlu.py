# import re
# import pandas as pd
# from rapidfuzz import process

# # ---------------- Load CSVs ----------------
# try:
#     attendance = pd.read_csv("attendance.csv")
# except Exception as e:
#     print("⚠️ Error loading attendance.csv:", e)
#     attendance = pd.DataFrame(columns=["name", "overall_percentage", "detention_status"])

# try:
#     timetable = pd.read_csv("timetable.csv")
# except Exception as e:
#     print("⚠️ Error loading timetable.csv:", e)
#     timetable = pd.DataFrame(columns=["day", "time", "subject", "faculty", "room"])

# # ---------------- Preprocess Data ----------------

# STUDENT_NAMES = [str(name).lower().strip() for name in attendance.get("name", pd.Series([])).dropna().tolist()]
# SUBJECTS = [str(sub).lower().strip() for sub in timetable.get("subject", pd.Series([])).dropna().unique().tolist()]
# DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]

# # ---------------- Intent + Entity Extraction ----------------
# def detect_intent(user_input: str):
#     text = user_input.lower().strip()
#     entities = {}

#     # ---------- Student name detection ----------
#     match = process.extractOne(text, STUDENT_NAMES)
#     if match:
#         best_match, score, _ = match 
#         if score > 80:
#             entities["student"] = best_match

#     # ---------- Subject detection ----------
#     match = process.extractOne(text, SUBJECTS)
#     if match:
#         best_match, score, _ = match 
#         if score > 80:
#             entities["subject"] = best_match

#     # ---------- Day detection ----------
#     for d in DAYS:
#         if d in text:
#             entities["day"] = d

#     # ---------- Intent classification ----------
#     if "attendance" in text:
#         return {"intent": "attendance", "entities": entities}
#     elif "timetable" in text or "lecture" in text or "class" in text:
#         return {"intent": "timetable", "entities": entities}
#     else:
#         return {"intent": "unknown", "entities": entities}


# nlu.py
# """
# NLU with English + Hinglish support.
# Returns a dict: {"intent": "...", "entities": {...}}
# Works with CSVs located at code/resources/... or code/attendance.csv and code/timetable.csv
# """

# import os
# import re
# import pandas as pd
# from rapidfuzz import process, fuzz

# BASE = os.path.dirname(__file__)

# # Try several candidate CSV paths (cleaned files first)
# ATT_CANDIDATES = [
#     os.path.join(BASE, "resources", "attendance_clean.csv"),
#     os.path.join(BASE, "resources", "attendance.csv"),
#     os.path.join(BASE, "attendance_clean.csv"),
#     os.path.join(BASE, "attendance.csv"),
# ]
# TT_CANDIDATES = [
#     os.path.join(BASE, "resources", "timetable_clean.csv"),
#     os.path.join(BASE, "resources", "timetable.csv"),
#     os.path.join(BASE, "timetable_clean.csv"),
#     os.path.join(BASE, "timetable.csv"),
# ]

# def load_first(candidates):
#     for p in candidates:
#         if os.path.exists(p):
#             try:
#                 return pd.read_csv(p, dtype=str)
#             except Exception:
#                 try:
#                     return pd.read_csv(p, engine="python", dtype=str)
#                 except Exception:
#                     pass
#     return pd.DataFrame()

# attendance = load_first(ATT_CANDIDATES)
# timetable = load_first(TT_CANDIDATES)

# # Normalize attendance/timetable column names to lower
# if not attendance.empty:
#     attendance.columns = [c.strip().lower() for c in attendance.columns]
# if not timetable.empty:
#     timetable.columns = [c.strip().lower() for c in timetable.columns]

# # Build student and subject lists
# STUDENT_RAW = attendance.get("name", pd.Series([], dtype=str)).dropna().astype(str).tolist()
# STUDENT_NAMES = [s.strip() for s in STUDENT_RAW if s.strip()]

# SUBJECT_RAW = timetable.get("subject", pd.Series([], dtype=str)).dropna().astype(str).tolist()
# SUBJECTS = [s.strip() for s in SUBJECT_RAW if s.strip()]

# # Days mapping (Hinglish + English variants)
# DAY_SYNONYMS = {
#     "monday": ["monday", "mon", "som", "somvar", "somvaar"],
#     "tuesday": ["tuesday", "tue", "mangal", "mangalvar", "mangalvaar"],
#     "wednesday": ["wednesday", "wed", "budh", "budhvar", "budhvaar"],
#     "thursday": ["thursday", "thu", "guru", "guruvar", "guruvaar"],
#     "friday": ["friday", "fri", "shukra", "shukravar", "shukravar"],
#     "saturday": ["saturday", "sat", "sanivaar", "sani", "shanivar"],
#     "sunday": ["sunday", "sun", "ravivar", "itvaar"],
#     # relative days
#     "today": ["aaj", "today"],
#     "tomorrow": ["kal", "tomorrow"],
#     "day_after_tomorrow": ["parson", "parsoon", "day after tomorrow"]
# }

# # Hinglish+English intent keywords
# ATTENDANCE_KEYWORDS = [
#     "attendance", "attendance batao", "attendance dikhao", "mera attendance",
#     "mujhe attendance", "kitna present", "kitna absent", "present kitne",
#     "total attendance", "attendance ka", "present", "absent", "overall"
# ]
# TIMETABLE_KEYWORDS = [
#     "timetable", "schedule", "class", "lecture", "timetable dikhao",
#     "kab", "kab hai", "class kab", "lecture kab", "aaj ka timetable",
#     "kal ka timetable"
# ]
# GREETING_KEYWORDS = ["hi", "hello", "namaste", "namaskar", "hey", "hello ji"]
# GOODBYE_KEYWORDS = ["bye", "goodbye", "quit", "exit"]

# # small utility functions
# def normalize_text(text: str) -> str:
#     if not text:
#         return ""
#     t = text.lower().strip()
#     # keep spaces, remove punctuation except percent sign and hyphen
#     t = re.sub(r"[^\w\s%\-]", " ", t)
#     t = re.sub(r"\s+", " ", t).strip()
#     return t

# def replace_hinglish_phrases(text: str) -> str:
#     """
#     Replace common Hinglish multi-word phrases with english single tokens to help intent matching.
#     """
#     mapping = {
#         "attendance batao": "attendance",
#         "attendance dikhao": "attendance",
#         "mera attendance": "attendance",
#         "mujhe attendance": "attendance",
#         "kitna present": "present_count",
#         "kitna absent": "absent_count",
#         "aaj ka timetable": "timetable today",
#         "kal ka timetable": "timetable tomorrow",
#         "kya": "", "please": ""
#     }
#     out = text
#     for k, v in mapping.items():
#         out = out.replace(k, v)
#     return out

# def find_day(text: str):
#     t = text.lower()
#     for canonical, syns in DAY_SYNONYMS.items():
#         for s in syns:
#             if s in t:
#                 return canonical
#     return None

# # For robust name matching we normalize name tokens (order-insensitive)
# def normalize_name_tokens(s: str) -> str:
#     tokens = [tok for tok in re.findall(r"[A-Za-z0-9]+", str(s).lower()) if tok]
#     tokens_sorted = sorted(tokens)
#     return " ".join(tokens_sorted)

# # Prepare normalized map for student names
# NORMALIZED_NAME_MAP = {}
# for raw in STUDENT_NAMES:
#     key = normalize_name_tokens(raw)
#     if key:
#         NORMALIZED_NAME_MAP[key] = raw

# NORMALIZED_NAME_KEYS = list(NORMALIZED_NAME_MAP.keys())

# # Also prepare subject normalized for fuzzy match
# NORMALIZED_SUBJECTS = [s.lower() for s in SUBJECTS]

# # fuzzy match helpers
# def fuzzy_match_name(query: str, cutoff: int = 65):
#     """
#     Attempt to match query to a student name.
#     Approach:
#       1) If an exact or substring match exists in original names, return immediately.
#       2) Otherwise normalize tokens and fuzzy-match normalized strings.
#     """
#     q = str(query).lower().strip()
#     # direct substring in original names
#     for s in STUDENT_NAMES:
#         if s.lower() in q or q in s.lower():
#             return s

#     # normalized token match
#     qnorm = normalize_name_tokens(q)
#     if not qnorm:
#         return None

#     # try fuzzy match on normalized keys
#     match = process.extractOne(qnorm, NORMALIZED_NAME_KEYS, scorer=fuzz.WRatio)
#     if match:
#         best, score, _ = match
#         if score >= cutoff:
#             return NORMALIZED_NAME_MAP.get(best)
#     return None

# def fuzzy_match_subject(query: str, cutoff: int = 65):
#     q = str(query).lower().strip()
#     if not q:
#         return None
#     # try exact contains first
#     for s in SUBJECTS:
#         if q in s.lower() or s.lower() in q:
#             return s
#     # fuzzy
#     match = process.extractOne(q, NORMALIZED_SUBJECTS, scorer=fuzz.WRatio)
#     if match:
#         best, score, _ = match
#         if score >= cutoff:
#             # find original subject with this lowercase form
#             for orig in SUBJECTS:
#                 if orig.lower() == best:
#                     return orig
#     return None

# # Main detect_intent function
# def detect_intent(user_input: str):
#     raw = user_input or ""
#     text = normalize_text(raw)
#     text = replace_hinglish_phrases(text)

#     entities = {}

#     # greetings
#     if any(w in text for w in GREETING_KEYWORDS):
#         return {"intent": "greet", "entities": {}}

#     # goodbye
#     if text.strip() in GOODBYE_KEYWORDS:
#         return {"intent": "goodbye", "entities": {}}

#     # check for attendance keywords (either english or hinglish mapped)
#     if any(kw in text for kw in ATTENDANCE_KEYWORDS):
#         # attempt to find student in text
#         # first direct name matches
#         student = None
#         # try each student raw name direct presence
#         for s in STUDENT_NAMES:
#             if s.lower() in text:
#                 student = s
#                 break
#         # try fuzzy normalized matching
#         if not student:
#             student = fuzzy_match_name(text, cutoff=60)
#         entities["student"] = student

#         # day detection
#         day = find_day(text)
#         if day:
#             entities["day"] = day

#         return {"intent": "attendance", "entities": entities}

#     # check for timetable queries
#     if any(kw in text for kw in TIMETABLE_KEYWORDS) or "lecture" in text or "class" in text:
#         # try subject detection
#         subject = None
#         # try to extract subject-like token by pattern: "of <word>" or "<subject> lecture"
#         m = re.search(r"(?:of|for)\s+([A-Za-z&\-\s0-9]+)", text)
#         if m:
#             cand = m.group(1).strip()
#             subject = fuzzy_match_subject(cand, cutoff=60)
#         if not subject:
#             # try fuzzy on whole text
#             subject = fuzzy_match_subject(text, cutoff=60)

#         entities["subject"] = subject

#         # day detection
#         day = find_day(text)
#         if day:
#             entities["day"] = day

#         return {"intent": "timetable", "entities": entities}

#     # fallback: try student-only queries (like 'mrunal nitin kale')
#     student = fuzzy_match_name(text, cutoff=65)
#     if student:
#         return {"intent": "attendance", "entities": {"student": student}}

#     # try subject-only fallback
#     subject = fuzzy_match_subject(text, cutoff=65)
#     if subject:
#         return {"intent": "timetable", "entities": {"subject": subject}}

#     return {"intent": "fallback", "entities": {}}

# # If run standalone, test a few phrases
# if __name__ == "__main__":
#     tests = [
#         "what is total attendance of jarad vaibhav shahaji",
#         "mera attendance batao",
#         "mujhe mrunal ka attendance batao",
#         "TOC lecture kab hai",
#         "kal TOC kab hai",
#         "kale mrunal nitin attendance"
#     ]
#     for t in tests:
#         print("Input:", t)
#         print("NLU:", detect_intent(t))
#         print("----")
# nlu.py
# """
# NLU with English + Hinglish + Hindi support.
# Returns a dict: {"intent": "...", "entities": {...}"}
# Supports attendance, timetable, greetings, goodbye, fallback.
# """

# import os
# import re
# import pandas as pd
# from rapidfuzz import process, fuzz

# BASE = os.path.dirname(__file__)

# # --- CSV paths ---
# ATT_CANDIDATES = [
#     os.path.join(BASE, "resources", "attendance_clean.csv"),
#     os.path.join(BASE, "resources", "attendance.csv"),
#     os.path.join(BASE, "attendance_clean.csv"),
#     os.path.join(BASE, "attendance.csv"),
# ]
# TT_CANDIDATES = [
#     os.path.join(BASE, "resources", "timetable_clean.csv"),
#     os.path.join(BASE, "resources", "timetable.csv"),
#     os.path.join(BASE, "timetable_clean.csv"),
#     os.path.join(BASE, "timetable.csv"),
# ]

# # --- Load CSV safely ---
# def load_first(candidates):
#     for p in candidates:
#         if os.path.exists(p):
#             try:
#                 return pd.read_csv(p, dtype=str)
#             except Exception:
#                 try:
#                     return pd.read_csv(p, engine="python", dtype=str)
#                 except Exception:
#                     pass
#     return pd.DataFrame()

# attendance = load_first(ATT_CANDIDATES)
# timetable = load_first(TT_CANDIDATES)

# # --- Normalize column names ---
# if not attendance.empty:
#     attendance.columns = [c.strip().lower() for c in attendance.columns]
# if not timetable.empty:
#     timetable.columns = [c.strip().lower() for c in timetable.columns]

# # --- Student and subject lists ---
# STUDENT_RAW = attendance.get("name", pd.Series([], dtype=str)).dropna().astype(str).tolist()
# STUDENT_NAMES = [s.strip() for s in STUDENT_RAW if s.strip()]

# SUBJECT_RAW = timetable.get("subject", pd.Series([], dtype=str)).dropna().astype(str).tolist()
# SUBJECTS = [s.strip() for s in SUBJECT_RAW if s.strip()]

# # --- Hindi name mapping (reference) ---
# HINDI_NAME_MAP = {
#     "जारद वैभव शाहाजी": "JARAD VAIBHAV SHAHAJI",
#     "अनिकेत खलाटे": "KHALATE ANIKET SATISH",
#     "अद्वैत भोसल": "BHOSALE ADVAIT ANIL",
#     "यश चावन": "CHAVAN YASH SANTOSH",
#     "साहिल फाल्के": "PHALKE SAHIL SHARAD",
#     "महेश पाठक": "PATHAK MAHESH ANIL",
#     "यशराज अगवाने": "AGAWANE YASHRAJ VILAS",
#     "दिव्या अम्भुरे": "AMBHURE DIVYA DATTA",
#     "अमित पटले": "AMIT PATLE",
#     "जुबर अतार": "ATAR JUBER SAMID",
#     "प्रथमेश बंडेवार": "BANDEWAR PRATHAMESH SANTOSH",
#     "विनकेश बैंकऱ": "BANKAR VENKATESH SATISH",
#     "अनिकेत भोकारे": "BHOKARE ANIKET BALAJI",
#     "रुषिकेश भोसल": "BHOSALE RUSHIKESH SANTOSH",
#     "जीनीशा भुटेकर": "BHUTEKAR JEENISHA SANJAY",
#     "लक्ष्मण चावन": "CHAVAN LAXMAN ATMARAM",
#     "प्रणव चावन": "CHAVAN PRANAV SATISH"
#     # Add all remaining students here
# }

# # --- Days mapping (English + Hinglish + Hindi) ---
# DAY_SYNONYMS = {
#     "monday": ["monday", "mon", "som", "somvar", "somvaar", "सोमवार", "सोम"],
#     "tuesday": ["tuesday", "tue", "mangal", "mangalvar", "mangalvaar", "मंगलवार", "मंगल"],
#     "wednesday": ["wednesday", "wed", "budh", "budhvar", "budhvaar", "बुधवार", "बुध"],
#     "thursday": ["thursday", "thu", "guru", "guruvar", "guruvaar", "गुरुवार", "गुरु"],
#     "friday": ["friday", "fri", "shukra", "shukravar", "शुक्रवार", "शुक्र"],
#     "saturday": ["saturday", "sat", "sanivaar", "sani", "shanivar", "शनिवार", "शनि"],
#     "sunday": ["sunday", "sun", "ravivar", "itvaar", "रविवार", "रवि"],
#     "today": ["aaj", "today", "आज"],
#     "tomorrow": ["kal", "tomorrow", "कल"],
#     "day_after_tomorrow": ["parson", "parsoon", "day after tomorrow", "परसों", "परसू"]
# }

# # --- Keywords ---
# ATTENDANCE_KEYWORDS = [
#     "attendance", "attendance batao", "attendance dikhao", "mera attendance",
#     "mujhe attendance", "kitna present", "kitna absent", "present kitne",
#     "total attendance", "attendance ka", "present", "absent", "overall",
#     "उपस्थिति", "मुझे उपस्थिति बताओ", "मेरा उपस्थिति", "कितना हाज़िर", "कितना अनुपस्थित"
# ]

# TIMETABLE_KEYWORDS = [
#     "timetable", "schedule", "class", "lecture", "timetable dikhao",
#     "kab", "kab hai", "class kab", "lecture kab", "aaj ka timetable",
#     "kal ka timetable",
#     "समय सारणी", "कक्षा", "लेक्चर", "कब है कक्षा", "आज की समय सारणी", "कल की समय सारणी"
# ]

# GREETING_KEYWORDS = ["hi", "hello", "namaste", "namaskar", "hey", "hello ji", "नमस्ते", "नमस्कार"]
# GOODBYE_KEYWORDS = ["bye", "goodbye", "quit", "exit", "अलविदा"]

# # --- Utility functions ---
# def normalize_text(text: str) -> str:
#     if not text:
#         return ""
#     t = text.lower().strip()
#     t = re.sub(r"[^\w\s\u0900-\u097F%\-]", " ", t)
#     t = re.sub(r"\s+", " ", t).strip()
#     return t

# def replace_phrases(text: str) -> str:
#     mapping = {
#         "attendance batao": "attendance",
#         "attendance dikhao": "attendance",
#         "mera attendance": "attendance",
#         "mujhe attendance": "attendance",
#         "kitna present": "present_count",
#         "kitna absent": "absent_count",
#         "aaj ka timetable": "timetable today",
#         "kal ka timetable": "timetable tomorrow",
#         "मुझे उपस्थिति बताओ": "attendance",
#         "मेरा उपस्थिति": "attendance",
#         "कितना हाज़िर": "present_count",
#         "कितना अनुपस्थित": "absent_count",
#         "आज की समय सारणी": "timetable today",
#         "कल की समय सारणी": "timetable tomorrow",
#         "कक्षा कब है": "timetable",
#         "कृपया": "",
#         "कया": ""
#     }
#     for k, v in mapping.items():
#         text = text.replace(k, v)
#     return text

# def find_day(text: str):
#     t = text.lower()
#     for canonical, syns in DAY_SYNONYMS.items():
#         for s in syns:
#             if s in t:
#                 return canonical
#     return None

# def normalize_name_tokens(s: str) -> str:
#     tokens = [tok for tok in re.findall(r"[A-Za-z\u0900-\u097F0-9]+", str(s).lower()) if tok]
#     tokens_sorted = sorted(tokens)
#     return " ".join(tokens_sorted)

# # --- Prepare normalized name lists for fuzzy matching ---
# NORMALIZED_NAME_MAP = {normalize_name_tokens(s): s for s in STUDENT_NAMES}
# NORMALIZED_NAME_KEYS = list(NORMALIZED_NAME_MAP.keys())

# # Also include Hindi names normalized
# NORMALIZED_HINDI_KEYS = {normalize_name_tokens(k): v for k, v in HINDI_NAME_MAP.items()}

# # --- Fuzzy match student names ---
# def fuzzy_match_name(query: str, cutoff: int = 60):
#     q = normalize_name_tokens(query)
#     if not q:
#         return None
#     # First try exact match in Hindi map
#     if q in NORMALIZED_HINDI_KEYS:
#         return NORMALIZED_HINDI_KEYS[q]
#     # Then try direct match in English names
#     match = process.extractOne(q, NORMALIZED_NAME_KEYS, scorer=fuzz.WRatio)
#     if match:
#         best, score, _ = match
#         if score >= cutoff:
#             return NORMALIZED_NAME_MAP.get(best)
#     # Fallback: fuzzy match in Hindi keys
#     match_hindi = process.extractOne(q, list(NORMALIZED_HINDI_KEYS.keys()), scorer=fuzz.WRatio)
#     if match_hindi:
#         best, score, _ = match_hindi
#         if score >= cutoff:
#             return NORMALIZED_HINDI_KEYS.get(best)
#     return None

# def fuzzy_match_subject(query: str, cutoff: int = 60):
#     q = query.lower().strip()
#     if not q:
#         return None
#     for s in SUBJECTS:
#         if q in s.lower() or s.lower() in q:
#             return s
#     match = process.extractOne(q, [s.lower() for s in SUBJECTS], scorer=fuzz.WRatio)
#     if match:
#         best, score, _ = match
#         if score >= cutoff:
#             for orig in SUBJECTS:
#                 if orig.lower() == best:
#                     return orig
#     return None

# # --- Main detect_intent ---
# def detect_intent(user_input: str):
#     text = normalize_text(user_input)
#     text = replace_phrases(text)
#     entities = {}

#     # Greetings
#     if any(w in text for w in GREETING_KEYWORDS):
#         return {"intent": "greet", "entities": {}}
#     # Goodbye
#     if text.strip() in GOODBYE_KEYWORDS:
#         return {"intent": "goodbye", "entities": {}}
#     # Attendance
#     if any(kw in text for kw in ATTENDANCE_KEYWORDS):
#         student = fuzzy_match_name(text)
#         entities["student"] = student
#         day = find_day(text)
#         if not day:
#             day = "today"
#         entities["day"] = day
#         return {"intent": "attendance", "entities": entities}
#     # Timetable
#     if any(kw in text for kw in TIMETABLE_KEYWORDS) or "lecture" in text or "class" in text:
#         subject = None
#         m = re.search(r"(?:of|for)\s+([A-Za-z&\-\s0-9\u0900-\u097F]+)", text)
#         if m:
#             subject = fuzzy_match_subject(m.group(1).strip())
#         if not subject:
#             subject = fuzzy_match_subject(text)
#         entities["subject"] = subject
#         day = find_day(text)
#         if day:
#             entities["day"] = day
#         return {"intent": "timetable", "entities": entities}
#     # Fallback student-only
#     student = fuzzy_match_name(text)
#     if student:
#         entities["student"] = student
#         entities["day"] = "today"
#         return {"intent": "attendance", "entities": entities}
#     # Fallback subject-only
#     subject = fuzzy_match_subject(text)
#     if subject:
#         return {"intent": "timetable", "entities": {"subject": subject}}
#     # Default fallback
#     return {"intent": "fallback", "entities": {}}

# # --- Test ---
# if __name__ == "__main__":
#     tests = [
#         "मुझे जारद वैभव शाहाजी की उपस्थिति बताओ",
#         "जारद वैभव शाहाजी की उपस्थिति",
#         "कल जारद वैभव शाहाजी की उपस्थिति",
#         "शुक्रवार जारद वैभव शाहाजी की उपस्थिति",
#         "मेरा उपस्थिति जारद वैभव शाहाजी",
#     ]
#     for t in tests:
#         print("Input:", t)
#         print("NLU:", detect_intent(t))
#         print("----")
# nlu.py
# """
# NLU with English + Hinglish + Hindi support.
# Detects intent and entities (attendance/timetable/greet/fallback)
# """

# import os
# import re
# import pandas as pd
# from rapidfuzz import process, fuzz

# BASE = os.path.dirname(__file__)

# # --- CSV paths ---
# ATT_CANDIDATES = [
#     os.path.join(BASE, "resources", "attendance_clean.csv"),
#     os.path.join(BASE, "resources", "attendance.csv"),
#     os.path.join(BASE, "attendance_clean.csv"),
#     os.path.join(BASE, "attendance.csv"),
# ]

# # --- Load CSV ---
# def load_first(candidates):
#     for p in candidates:
#         if os.path.exists(p):
#             try:
#                 return pd.read_csv(p, dtype=str)
#             except:
#                 try:
#                     return pd.read_csv(p, engine="python", dtype=str)
#                 except:
#                     pass
#     return pd.DataFrame()

# attendance = load_first(ATT_CANDIDATES)

# if not attendance.empty:
#     attendance.columns = [c.strip().lower() for c in attendance.columns]

# # --- Student list ---
# STUDENT_RAW = attendance.get("name", pd.Series([], dtype=str)).dropna().astype(str).tolist()
# STUDENT_NAMES = [s.strip() for s in STUDENT_RAW if s.strip()]

# # --- Hindi name map ---
# HINDI_NAME_MAP = {
#     "जारद वैभव शाहाजी": "JARAD VAIBHAV SHAHAJI",
#     "अनिकेत खलाटे": "KHALATE ANIKET SATISH",
#     "अद्वैत भोसल": "BHOSALE ADVAIT ANIL",
#     "यश चावन": "CHAVAN YASH SANTOSH",
#     # add all students
# }

# # --- Day mapping ---
# DAY_SYNONYMS = {
#     "monday": ["monday", "mon", "सोमवार", "सोम"],
#     "tuesday": ["tuesday", "tue", "मंगलवार", "मंगल"],
#     "wednesday": ["wednesday", "wed", "बुधवार", "बुध"],
#     "thursday": ["thursday", "thu", "गुरुवार", "गुरु"],
#     "friday": ["friday", "fri", "शुक्रवार", "शुक्र"],
#     "saturday": ["saturday", "sat", "शनिवार", "शनि"],
#     "sunday": ["sunday", "sun", "रविवार", "रवि"],
#     "today": ["aaj", "आज", "today"],
#     "tomorrow": ["kal", "कल", "tomorrow"],
# }

# # --- Keywords ---
# ATTENDANCE_KEYWORDS = [
#     "attendance", "attendance batao", "attendance dikhao", "mera attendance",
#     "mujhe attendance", "उपस्थिति", "मुझे उपस्थिति बताओ", "मेरा उपस्थिति"
# ]
# GREETING_KEYWORDS = ["hi", "hello", "namaste", "नमस्ते"]
# GOODBYE_KEYWORDS = ["bye", "goodbye", "exit", "अलविदा"]

# # --- Utility functions ---
# def normalize_text(text):
#     t = text.lower().strip()
#     t = re.sub(r"[^\w\s\u0900-\u097F]", " ", t)
#     t = re.sub(r"\s+", " ", t).strip()
#     return t

# def replace_phrases(text):
#     mapping = {
#         "attendance batao": "attendance",
#         "attendance dikhao": "attendance",
#         "mera attendance": "attendance",
#         "mujhe attendance": "attendance",
#         "मुझे उपस्थिति बताओ": "attendance",
#         "मेरा उपस्थिति": "attendance",
#     }
#     for k, v in mapping.items():
#         text = text.replace(k, v)
#     return text

# def find_day(text):
#     t = text.lower()
#     for canonical, syns in DAY_SYNONYMS.items():
#         for s in syns:
#             if s in t:
#                 return canonical
#     return None

# def normalize_name_tokens(s):
#     tokens = [tok for tok in re.findall(r"[A-Za-z\u0900-\u097F0-9]+", str(s).lower()) if tok]
#     tokens_sorted = sorted(tokens)
#     return " ".join(tokens_sorted)

# # --- Prepare normalized maps ---
# NORMALIZED_NAME_MAP = {normalize_name_tokens(s): s for s in STUDENT_NAMES}
# NORMALIZED_NAME_KEYS = list(NORMALIZED_NAME_MAP.keys())
# NORMALIZED_HINDI_KEYS = {normalize_name_tokens(k): v for k, v in HINDI_NAME_MAP.items()}

# # --- Fuzzy match student names ---
# def fuzzy_match_name(query, cutoff=60):
#     q = normalize_name_tokens(query)
#     if not q:
#         return None
#     if q in NORMALIZED_HINDI_KEYS:
#         return NORMALIZED_HINDI_KEYS[q]
#     match = process.extractOne(q, NORMALIZED_NAME_KEYS, scorer=fuzz.WRatio)
#     if match:
#         best, score, _ = match
#         if score >= cutoff:
#             return NORMALIZED_NAME_MAP.get(best)
#     match_hindi = process.extractOne(q, list(NORMALIZED_HINDI_KEYS.keys()), scorer=fuzz.WRatio)
#     if match_hindi:
#         best, score, _ = match_hindi
#         if score >= cutoff:
#             return NORMALIZED_HINDI_KEYS.get(best)
#     return None

# # --- Main intent detection ---
# def detect_intent(user_input):
#     text = normalize_text(user_input)
#     text = replace_phrases(text)
#     entities = {}

#     if any(w in text for w in GREETING_KEYWORDS):
#         return {"intent": "greet", "entities": {}}
#     if text.strip() in GOODBYE_KEYWORDS:
#         return {"intent": "goodbye", "entities": {}}
#     if any(kw in text for kw in ATTENDANCE_KEYWORDS):
#         student = fuzzy_match_name(text)
#         entities["student"] = student
#         entities["day"] = find_day(text) or "today"
#         return {"intent": "attendance", "entities": entities}
#     student = fuzzy_match_name(text)
#     if student:
#         entities["student"] = student
#         entities["day"] = "today"
#         return {"intent": "attendance", "entities": entities}

#     return {"intent": "fallback", "entities": {}}
"""
NLU: Detects intent and entities from user input.
Supports English, Hinglish, and Hindi queries.
Returns dict: {"intent": "...", "entities": {...}"}
"""
import os
import re
import pandas as pd
from rapidfuzz import process, fuzz

BASE = os.path.dirname(__file__)

# --- CSV paths ---
ATT_CANDIDATES = [
    os.path.join(BASE, "resources", "attendance_clean.csv"),
    os.path.join(BASE, "resources", "attendance.csv"),
    os.path.join(BASE, "attendance_clean.csv"),
    os.path.join(BASE, "attendance.csv"),
]

# --- Load CSV safely ---
def load_first(candidates):
    for p in candidates:
        if os.path.exists(p):
            try:
                return pd.read_csv(p, dtype=str)
            except:
                try:
                    return pd.read_csv(p, engine="python", dtype=str)
                except:
                    pass
    return pd.DataFrame()

attendance = load_first(ATT_CANDIDATES)

if not attendance.empty:
    attendance.columns = [c.strip().lower() for c in attendance.columns]

# --- Student list ---
STUDENT_RAW = attendance.get("name", pd.Series([], dtype=str)).dropna().astype(str).tolist()
STUDENT_NAMES = [s.strip() for s in STUDENT_RAW if s.strip()]

# --- Hindi name map ---
HINDI_NAME_MAP = {
    "जारद वैभव शाहाजी": "JARAD VAIBHAV SHAHAJI",
    "अनिकेत खलाटे": "KHALATE ANIKET SATISH",
    "अद्वैत भोसल": "BHOSALE ADVAIT ANIL",
    "यश चावन": "CHAVAN YASH SANTOSH",
    # Add remaining students here
}

# --- Keywords ---
ATTENDANCE_KEYWORDS = [
    "attendance", "attendance batao", "attendance dikhao",
    "mera attendance", "mujhe attendance",
    "उपस्थिति", "मुझे उपस्थिति बताओ", "मेरा उपस्थिति"
]
GREETING_KEYWORDS = ["hi", "hello", "namaste", "नमस्ते"]
GOODBYE_KEYWORDS = ["bye", "goodbye", "exit", "अलविदा"]

# --- Utility functions ---
def normalize_text(text):
    t = text.lower().strip()
    t = re.sub(r"[^\w\s\u0900-\u097F]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t

def replace_phrases(text):
    mapping = {
        "attendance batao": "attendance",
        "attendance dikhao": "attendance",
        "mera attendance": "attendance",
        "mujhe attendance": "attendance",
        "मुझे उपस्थिति बताओ": "attendance",
        "मेरा उपस्थिति": "attendance",
    }
    for k, v in mapping.items():
        text = text.replace(k, v)
    return text

def normalize_name_tokens(s):
    tokens = [tok for tok in re.findall(r"[A-Za-z\u0900-\u097F0-9]+", str(s).lower()) if tok]
    tokens_sorted = sorted(tokens)
    return " ".join(tokens_sorted)

# --- Prepare normalized maps ---
NORMALIZED_NAME_MAP = {normalize_name_tokens(s): s for s in STUDENT_NAMES}
NORMALIZED_NAME_KEYS = list(NORMALIZED_NAME_MAP.keys())
NORMALIZED_HINDI_KEYS = {normalize_name_tokens(k): v for k, v in HINDI_NAME_MAP.items()}

# --- Fuzzy match student names ---
def fuzzy_match_name(query, cutoff=60):
    q = normalize_name_tokens(query)
    if not q:
        return None
    if q in NORMALIZED_HINDI_KEYS:
        return NORMALIZED_HINDI_KEYS[q]
    match = process.extractOne(q, NORMALIZED_NAME_KEYS, scorer=fuzz.WRatio)
    if match:
        best, score, _ = match
        if score >= cutoff:
            return NORMALIZED_NAME_MAP.get(best)
    match_hindi = process.extractOne(q, list(NORMALIZED_HINDI_KEYS.keys()), scorer=fuzz.WRatio)
    if match_hindi:
        best, score, _ = match_hindi
        if score >= cutoff:
            return NORMALIZED_HINDI_KEYS.get(best)
    return None

# --- Main intent detection ---
def detect_intent(user_input):
    text = normalize_text(user_input)
    text = replace_phrases(text)
    entities = {}

    # Greetings
    if any(w in text for w in GREETING_KEYWORDS):
        return {"intent": "greet", "entities": {}}

    # Goodbye
    if text.strip() in GOODBYE_KEYWORDS:
        return {"intent": "goodbye", "entities": {}}

    # Attendance
    if any(kw in text for kw in ATTENDANCE_KEYWORDS):
        student = fuzzy_match_name(text)
        entities["student"] = student
        entities["day"] = "today"
        return {"intent": "attendance", "entities": entities}

    # Fallback student-only
    student = fuzzy_match_name(text)
    if student:
        entities["student"] = student
        entities["day"] = "today"
        return {"intent": "attendance", "entities": entities}

    # Default fallback
    return {"intent": "fallback", "entities": {}}
