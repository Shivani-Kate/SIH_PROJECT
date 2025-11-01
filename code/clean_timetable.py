# # import pandas as pd
# # from pathlib import Path
# # import re

# # BASE = Path(__file__).resolve().parents[1]
# # DATA = BASE / "data"

# # # Choose raw timetable CSV extracted earlier
# # raw_file = DATA / "timetable_page1_table1.csv"  # adjust filename if different
# # df = pd.read_csv(raw_file)

# # # Drop completely empty columns
# # df = df.dropna(axis=1, how='all')

# # # Normalize headers
# # df.columns = [str(c).strip().lower() for c in df.columns]

# # # Melt wide timetable into long format
# # df_long = df.melt(id_vars=['day'], var_name='time', value_name='entry')

# # # Parse entry into subject + faculty + room
# # def parse_entry(cell):
# #     if pd.isna(cell): return ("","","")
# #     text = str(cell)
# #     # Example: "ML(PMP)(115)"
# #     subject_match = re.match(r'([A-Za-z&\s\.]+)', text)
# #     subj = subject_match.group(1).strip() if subject_match else text
# #     facs = re.findall(r'\(([A-Z]+)\)', text)
# #     faculty = ",".join(facs)
# #     room_match = re.search(r'\((\d+)\)', text)
# #     room = room_match.group(1) if room_match else ""
# #     return (subj, faculty, room)

# # df_long[['subject','faculty','room']] = df_long['entry'].apply(lambda x: pd.Series(parse_entry(x)))
# # df_long = df_long[['day','time','subject','faculty','room']]

# # out = DATA / "timetable.csv"
# # df_long.to_csv(out, index=False, encoding="utf-8-sig")
# # print("✅ Saved cleaned timetable:", out)
# # code/clean_timetable.py
# import pandas as pd
# import re
# from pathlib import Path

# BASE = Path(__file__).resolve().parents[1]
# DATA = BASE / "data"
# RAW = DATA / "timetable_page1_table1.csv"   # <-- change filename if needed
# OUT = DATA / "timetable.csv"

# # Read raw timetable
# df = pd.read_csv(RAW, dtype=str, encoding='utf-8', low_memory=False)
# print("\n=== DEBUG: Raw Timetable ===")
# print("Columns:", list(df.columns))
# print(df.head(6).to_string(index=False))

# # Detect 'day' column or fallback to first column
# possible_day_col = None
# for c in df.columns:
#     if 'day' in c.lower():
#         possible_day_col = c
#         break

# if possible_day_col:
#     id_col = possible_day_col
#     time_cols = [c for c in df.columns if c != id_col]
#     df_long = df.melt(id_vars=[id_col], value_vars=time_cols,
#                       var_name='time', value_name='value')
#     df_long = df_long.rename(columns={id_col: 'day'})
# else:
#     # Assume first column is day
#     id_col = df.columns[0]
#     time_cols = [c for c in df.columns if c != id_col]
#     df_long = df.melt(id_vars=[id_col], value_vars=time_cols,
#                       var_name='time', value_name='value')
#     df_long = df_long.rename(columns={id_col: 'day'})

# print("\n=== DEBUG: Melted Timetable ===")
# print(df_long.head(10).to_string(index=False))

# # Function to parse timetable entries
# def parse_entry(e):
#     if pd.isna(e): 
#         return ('', '', '')
#     s = str(e)
#     # Subject is everything before first '('
#     subj_match = re.match(r'([A-Za-z&\.\s0-9-]+)', s)
#     subj = subj_match.group(1).strip() if subj_match else s
#     # Faculty: uppercase codes inside ()
#     facs = ",".join(re.findall(r'\(([A-Z]{2,6})\)', s))
#     # Room: numbers inside ()
#     room_match = re.search(r'\((\d{2,4})\)', s)
#     room = room_match.group(1) if room_match else ""
#     return subj, facs, room

# # Apply parsing
# parsed = df_long['value'].apply(lambda x: pd.Series(parse_entry(x)))
# parsed.columns = ['subject', 'faculty', 'room']

# # Final output dataframe
# out = pd.concat([df_long[['day','time']].reset_index(drop=True), parsed], axis=1)

# # Drop empty rows
# out = out[out['subject'].str.strip() != '']

# # Save cleaned timetable
# out.to_csv(OUT, index=False, encoding='utf-8-sig')
# print("\n✅ Saved cleaned timetable to:", OUT)
# print(out.head(12).to_string(index=False))


# clean_timetable.py
# Run this from code/ folder: python clean_timetable.py
import os
import re
import pandas as pd
from io import StringIO

SRC = os.path.join(os.path.dirname(__file__), "timetable.csv")  # original messy file
OUT_DIR = os.path.join(os.path.dirname(__file__), "resources")
os.makedirs(OUT_DIR, exist_ok=True)
OUT = os.path.join(OUT_DIR, "timetable_clean.csv")

# known weekdays for normalization
WEEKDAYS = ["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]

def unwrap_quoted_newlines(text):
    """
    Replace real newlines that occur INSIDE double quotes with a placeholder space,
    so pandas can parse rows correctly.
    """
    def replace(m):
        inner = m.group(1)
        inner_fixed = inner.replace("\n", " ").replace("\r", " ")
        return f'"{inner_fixed}"'
    # apply regex with DOTALL to catch multiline quoted fields
    return re.sub(r'"([^"]*?)"', replace, text, flags=re.S)

def header_and_data(text):
    # Find header line containing 'day' and 'time' and 'subject'
    lines = text.splitlines()
    for i, line in enumerate(lines):
        low = line.lower()
        if "day" in low and "time" in low and "subject" in low:
            return i, "\n".join(lines[i:])
    # fallback: try to find 'Class / Period' header row nearby
    for i, line in enumerate(lines):
        if "class / period" in line.lower() or "class / period" in line.lower():
            return i, "\n".join(lines[i:])
    # fallback: return whole text
    return 0, text

def clean_day_cell(cell):
    if pd.isna(cell):
        return ""
    s = str(cell)
    # remove non-letters and spaces, then try to map to weekday
    s_letters = re.sub(r'[^A-Za-z]', '', s)
    low = s_letters.lower()
    # direct match
    for d in WEEKDAYS:
        if d in low or low in d:
            return d.capitalize()
    # reversed case: try reverse the characters and check
    rev = low[::-1]
    for d in WEEKDAYS:
        if d in rev or rev in d:
            return d.capitalize()
    # fallback: cleanup common OCR noise then return raw
    return re.sub(r'\s+', ' ', s).strip()

def main():
    if not os.path.exists(SRC):
        print("ERROR: source file not found:", SRC)
        return

    raw = open(SRC, encoding="utf-8", errors="ignore").read()
    # replace newlines inside quoted fields
    raw_fixed = unwrap_quoted_newlines(raw)
    # find header + data block
    hi, block = header_and_data(raw_fixed)

    # Try to parse CSV from block
    try:
        df = pd.read_csv(StringIO(block), engine="python")
    except Exception as e:
        # sharper fallback: read with header=None and try to reconstruct columns
        lines = block.splitlines()
        # try to find a header-like line manually
        header_line = None
        for line in lines[:10]:
            if "day" in line.lower() and "time" in line.lower() and "subject" in line.lower():
                header_line = line
                break
        if header_line:
            # build new CSV text from header line onward
            start = block.find(header_line)
            block2 = block[start:]
            try:
                df = pd.read_csv(StringIO(block2), engine="python")
            except Exception as e2:
                print("Could not auto-parse timetable. Please inspect file manually.")
                return
        else:
            print("Could not find header in timetable file. Please inspect manually.")
            return

    # normalize column names
    df.columns = [c.strip().lower() for c in df.columns]
    # try to standardize known columns
    if "day" not in df.columns:
        for c in df.columns:
            if "day" in c:
                df = df.rename(columns={c:"day"})
                break
    if "time" not in df.columns:
        for c in df.columns:
            if "time" in c:
                df = df.rename(columns={c:"time"})
                break
    if "subject" not in df.columns:
        for c in df.columns:
            if "subject" in c or "class" in c:
                df = df.rename(columns={c:"subject"})
                break
    # Clean up day column values
    if "day" in df.columns:
        df["day"] = df["day"].apply(clean_day_cell)

    # clean time: merge multi-line times into single
    if "time" in df.columns:
        df["time"] = df["time"].astype(str).str.replace(r"\s+To\s+|\s+To\n|\n", " to ", regex=True).str.replace(r'\s+', ' ', regex=True).str.strip()

    # subject cleanup
    if "subject" in df.columns:
        df["subject"] = df["subject"].astype(str).str.replace(r'\n', ' ', regex=True).str.strip()

    # Save cleaned timetable
    out_path = OUT
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print("✅ Saved cleaned timetable to:", out_path)
    print(df.head(20).to_string(index=False))

if __name__ == "__main__":
    main()
