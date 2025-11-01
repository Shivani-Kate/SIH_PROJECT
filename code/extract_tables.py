import os
import pdfplumber
import pandas as pd

PDF_DIR = os.path.join(os.path.dirname(__file__), '..', 'pdfs')
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
os.makedirs(DATA_DIR, exist_ok=True)

def extract_tables(pdf_path, prefix):
    print(f"Extracting tables from {pdf_path}...")
    tables_found = 0
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            tables = page.extract_tables()
            for j, table in enumerate(tables, 1):
                df = pd.DataFrame(table[1:], columns=table[0])
                csv_file = os.path.join(DATA_DIR, f"{prefix}_page{i}_table{j}.csv")
                df.to_csv(csv_file, index=False, encoding='utf-8-sig')
                print(f"Saved table {tables_found + 1} to {csv_file}")
                tables_found += 1
    if tables_found == 0:
        print("No tables found.")
    else:
        print(f"Total {tables_found} tables extracted.")

if __name__ == "__main__":
    timetable_pdf = os.path.join(PDF_DIR, "timetable.pdf")
    attendance_pdf = os.path.join(PDF_DIR, "attendance.pdf")

    extract_tables(timetable_pdf, "timetable")
    extract_tables(attendance_pdf, "attendance")

if __name__ == "__main__":
    pdf_path = os.path.join(os.path.dirname(__file__), '..', 'pdfs', 'attendance.pdf')
    extract_tables(pdf_path, prefix="attendance")
if __name__ == "__main__":
    pdfs = {
        "attendance": "attendance.pdf",
        "timetable": "timetable.pdf"
    }

    for prefix, filename in pdfs.items():
        pdf_path = os.path.join(os.path.dirname(__file__), '..', 'pdfs', filename)
        extract_tables(pdf_path, prefix=prefix)
