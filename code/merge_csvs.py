import os
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')

def merge_csvs(prefix):
    files = [f for f in os.listdir(DATA_DIR) if f.startswith(prefix) and f.endswith(".csv")]
    files.sort()  # ensures correct order (page1, page2...)

    dfs = []
    for file in files:
        df = pd.read_csv(os.path.join(DATA_DIR, file))
        
        # Remove empty rows
        df = df.dropna(how="all")
        
        dfs.append(df)

    # Merge all DataFrames
    merged = pd.concat(dfs, ignore_index=True)

    # Remove duplicate headers (sometimes tables repeat column names)
    merged = merged.loc[merged[merged.columns[0]] != merged.columns[0]]

    # Save merged file
    out_path = os.path.join(DATA_DIR, f"{prefix}_merged.csv")
    merged.to_csv(out_path, index=False)
    print(f"✅ Merged CSV saved: {out_path}")

if __name__ == "__main__":
    merge_csvs("attendance")
    merge_csvs("timetable")
