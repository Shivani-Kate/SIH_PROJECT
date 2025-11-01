# # import pandas as pd
# # from pathlib import Path
# # import re

# # BASE = Path(__file__).resolve().parents[1]
# # DATA = BASE / "data"

# # raw_file = DATA / "attendance_page1_table1.csv"  # adjust if different
# # df = pd.read_csv(raw_file)

# # print("Original columns:", df.columns.tolist())

# # # Lowercase + strip
# # df.columns = [c.strip().lower() for c in df.columns]

# # # Correct mapping
# # mapping = {
# #     'roll no.': 'roll_no',
# #     'student name': 'name',
# #     'overall %': 'overall_percentage',
# #     'detention status': 'detention_status'
# # }

# # # Rename
# # df = df.rename(columns={c: mapping.get(c, c) for c in df.columns})

# # # Keep only needed columns
# # df = df[['roll_no','name','overall_percentage','detention_status']]

# # # Clean roll numbers (digits only)
# # df['roll_no'] = df['roll_no'].astype(str).str.extract(r'(\d+)')

# # # Convert % to float
# # df['overall_percentage'] = df['overall_percentage'].astype(str).str.replace('%','').astype(float)

# # # Save
# # out = DATA / "attendance.csv"
# # df.to_csv(out, index=False, encoding="utf-8-sig")
# # print("✅ Saved cleaned attendance:", out)
# # code/clean_attendance.py
# import pandas as pd
# import re
# from pathlib import Path

# BASE = Path(__file__).resolve().parents[1]
# DATA = BASE / "data"
# RAW = DATA / "attendance_page1_table1.csv"   # <-- change if your raw filename differs
# OUT = DATA / "attendance.csv"

# def safe_read(path):
#     try:
#         return pd.read_csv(path, dtype=str, encoding='utf-8', low_memory=False)
#     except Exception as e:
#         print("ERROR reading", path, e)
#         raise

# df = safe_read(RAW)

# print("\n=== DEBUG: raw file ===")
# print("path:", RAW)
# print("Original columns:", list(df.columns))
# print("\nFirst 8 rows preview:")
# print(df.head(8).to_string(index=False))

# # normalize column keys for matching, but keep original names
# orig_cols = list(df.columns)
# cols_lower = [c.strip().lower() for c in orig_cols]

# def find_column(key_substrings):
#     """Return the original column name that contains any of the key substrings (case-insensitive)."""
#     for k in key_substrings:
#         for orig, low in zip(orig_cols, cols_lower):
#             if k in low:
#                 return orig
#     return None

# # heuristics for likely column names (adjust the lists if needed)
# roll_col = find_column(['roll', 'reg', 'enrol', 'registration', 'sr. no', 'sr no'])
# name_col = find_column(['student name', 'student', 'name', 'candidate'])
# overall_col = find_column(['overall %', 'overall', 'overall%', 'overall percent', 'overall % attendance', 'overall % attendance'])
# present_count_col = find_column(['present', 'pr', 'th','total present'])
# total_count_col = find_column(['total lectures', 'total', 'lectures', 'total lec', 'total_lectures'])
# detention_col = find_column(['detain', 'remark', 'status', 'detention', 'remark'])

# print("\nDetected columns (best guess):")
# print("roll_col       ->", roll_col)
# print("name_col       ->", name_col)
# print("overall_col    ->", overall_col)
# print("present_count  ->", present_count_col)
# print("total_count    ->", total_count_col)
# print("detention_col  ->", detention_col)

# # If roll and name are in the same column (common), try to split:
# if roll_col is None and name_col is None:
#     # try to find column that contains both digits and letters
#     candidate = None
#     for orig in orig_cols:
#         sample = " ".join(df[orig].astype(str).head(5).tolist())
#         if re.search(r'\d', sample) and re.search(r'[A-Za-z]', sample):
#             candidate = orig
#             break
#     if candidate:
#         print("Found candidate combined column:", candidate)
#         # attempt to split: first token digits -> roll, rest -> name
#         rolls = []
#         names = []
#         for v in df[candidate].astype(str):
#             m = re.match(r'\s*(\d{4,12})\s*(.*)', v)
#             if m:
#                 rolls.append(m.group(1))
#                 names.append(m.group(2).strip())
#             else:
#                 # fallback: try find any number inside
#                 m2 = re.search(r'(\d{4,12})', v)
#                 if m2:
#                     rolls.append(m2.group(1))
#                     names.append(v.replace(m2.group(1), '').strip())
#                 else:
#                     rolls.append('')
#                     names.append(v.strip())
#         df['roll_candidate'] = rolls
#         df['name_candidate'] = names
#         roll_col = 'roll_candidate' if not roll_col else roll_col
#         name_col = 'name_candidate' if not name_col else name_col

# # If name missing, try other heuristics
# if name_col is None:
#     # pick the column with many alphabetic tokens in sample rows
#     best = None
#     best_alpha = -1
#     for orig in orig_cols:
#         sample = " ".join(df[orig].astype(str).head(6).tolist())
#         alpha_count = len(re.findall(r'[A-Za-z]{2,}', sample))
#         if alpha_count > best_alpha:
#             best_alpha = alpha_count
#             best = orig
#     name_col = best
#     print("Fallback name_col ->", name_col)

# # If overall percent not found but present+total exist, compute percent
# if overall_col is None and present_count_col and total_count_col:
#     print("Will compute overall % from present & total columns.")
#     try:
#         pres = df[present_count_col].astype(str).str.extract(r'(\d+)', expand=False).astype(float)
#         tot  = df[total_count_col].astype(str).str.extract(r'(\d+)', expand=False).astype(float)
#         df['computed_overall'] = (pres / tot * 100).round(2)
#         overall_col = 'computed_overall'
#     except Exception as e:
#         print("Could not compute overall %:", e)

# # Now create standard columns
# df_out = pd.DataFrame()
# # roll
# if roll_col:
#     df_out['roll_no'] = df[roll_col].astype(str).str.extract(r'(\d{4,12})', expand=False).fillna('').astype(str).str.strip()
# else:
#     df_out['roll_no'] = ''

# # name
# if name_col:
#     df_out['name'] = df[name_col].astype(str).str.replace(r'\s+', ' ', regex=True).str.strip()
# else:
#     df_out['name'] = ''

# # overall %
# if overall_col:
#     df_out['overall_percentage'] = df[overall_col].astype(str).str.replace('%','', regex=False).str.extract(r'(\d+\.?\d*)', expand=False)
# else:
#     df_out['overall_percentage'] = ''

# # detention status
# if detention_col:
#     df_out['detention_status'] = df[detention_col].astype(str).str.strip()
# else:
#     # try column named 'remark' or produce empty
#     df_out['detention_status'] = df.get('remark', pd.Series(['']*len(df))).astype(str)

# # Clean up types
# df_out['overall_percentage'] = pd.to_numeric(df_out['overall_percentage'], errors='coerce')

# print("\nPreview of cleaned DataFrame (first 8 rows):")
# print(df_out.head(8).to_string(index=False))

# # Check for required data presence
# missing_rolls = df_out['roll_no'].eq('').sum()
# missing_names = df_out['name'].eq('').sum()
# print(f"\nCounts: rows={len(df_out)}, missing_rolls={missing_rolls}, missing_names={missing_names}")

# # Save
# df_out.to_csv(OUT, index=False, encoding='utf-8-sig')
# print("\nSaved cleaned attendance to:", OUT)
# clean_attendance.py
# Run this from code/ folder: python clean_attendance.py
import os
import re
import pandas as pd
from io import StringIO

SRC = os.path.join(os.path.dirname(__file__), "attendance.csv")   # original (messy) file
OUT_DIR = os.path.join(os.path.dirname(__file__), "resources")
os.makedirs(OUT_DIR, exist_ok=True)
OUT = os.path.join(OUT_DIR, "attendance_clean.csv")

def find_header_and_rows(text):
    """Find header line that contains roll/name/overall/detention or at least 'name'."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        low = line.lower()
        if ("name" in low and ("overall" in low or "detention" in low)) or ("roll" in low and "name" in low):
            return i, lines[i:]
    # fallback: first line as header
    return 0, lines

def normalize_df(df):
    # normalize column names
    df.columns = [str(c).strip().lower() for c in df.columns]
    # try standard names
    if "student name" in df.columns and "name" not in df.columns:
        df = df.rename(columns={"student name": "name"})
    if "name" not in df.columns:
        # try to find a likely name column
        for c in df.columns:
            if "name" in c or "student" in c:
                df = df.rename(columns={c: "name"})
                break
    # strip whitespace, fix dtypes
    if "name" in df.columns:
        df["name"] = df["name"].astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
    # overall percentage to numeric if exists
    for cand in ["overall_percentage", "overall %", "overall%","overall"]:
        if cand in df.columns and "overall_percentage" not in df.columns:
            df = df.rename(columns={cand: "overall_percentage"})
            break
    if "overall_percentage" in df.columns:
        df["overall_percentage"] = pd.to_numeric(df["overall_percentage"].astype(str).str.replace("%",""), errors="coerce")
    # detention_status normalize
    for cand in ["detention_status","detain","status","remark"]:
        if cand in df.columns and "detention_status" not in df.columns:
            if cand != "detention_status":
                df = df.rename(columns={cand: "detention_status"})
            break
    return df

def main():
    if not os.path.exists(SRC):
        print("ERROR: source file not found:", SRC)
        return
    raw = open(SRC, encoding="utf-8", errors="ignore").read()
    # if the top contains Python code, remove everything before header
    header_idx, rows = find_header_and_rows(raw)
    prepared = "\n".join(rows)

    # Attempt to read CSV robustly; some rows may have extra commas or missing first field.
    # We will try pandas read_csv with python engine and then normalize.
    try:
        df = pd.read_csv(StringIO(prepared), engine="python")
    except Exception as e:
        # fallback: try manually cleaning leading/trailing garbage lines and read again
        cleaned_lines = []
        for line in prepared.splitlines():
            # skip obviously non-data lines (like 'import ' or 'print(')
            if re.match(r'^\s*(import |def |from |#)', line):
                continue
            cleaned_lines.append(line)
        txt2 = "\n".join(cleaned_lines)
        try:
            df = pd.read_csv(StringIO(txt2), engine="python")
        except Exception as e2:
            print("Failed to parse attendance CSV automatically. Showing error:", e2)
            print("You may need to open the file and correct header manually.")
            return

    df = normalize_df(df)

    # Drop rows with empty name
    if "name" in df.columns:
        df = df[df["name"].notna() & (df["name"].astype(str).str.strip() != "")]
    # Save cleaned CSV
    df.to_csv(OUT, index=False, encoding="utf-8-sig")
    print("✅ Saved cleaned attendance to:", OUT)
    print(df.head(10).to_string(index=False))

if __name__ == "__main__":
    main()
