import pandas as pd

# Load CSVs
attendance = pd.read_csv("attendance.csv")
timetable = pd.read_csv("timetable.csv")

# ---------- Attendance ----------
def student_summary(student_name: str):
    student_name = student_name.lower().strip()
    for _, row in attendance.iterrows():
        name = str(row["name"]).lower().strip()
        if student_name in name:
            return {
                "student": row["name"],
                "attendance": row["overall_percentage"],
                "status": row["detention_status"]
            }
    return None

# ---------- Timetable ----------
def get_timetable_by_subject(subject: str, day: str = None):
    subject = subject.lower()
    results = []
    for _, row in timetable.iterrows():
        row_subject = str(row["subject"]).lower()
        row_day = str(row["day"]).lower()
        if subject in row_subject and (day is None or day.lower() == row_day):
            results.append({
                "subject": row["subject"],
                "day": row["day"],
                "time": row["time"],
                "room": row["room"]
            })
    return results
