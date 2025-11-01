# # response.py
# """
# Generates fully proper Hindi responses for attendance queries.
# Student names and status are converted to Hindi.
# English queries remain in English.
# """

# # Attendance status translation
# STATUS_HINDI_MAP = {
#     "Prov. Detained": "अस्थायी रूप से रोका गया",
#     "Not Detained": "रोका नहीं गया"
# }

# # Student name mapping (English -> Hindi)
# ENGLISH_TO_HINDI_NAME = {
#     "JARAD VAIBHAV SHAHAJI": "जारद वैभव शाहाजी",
#     "KHALATE ANIKET SATISH": "अनिकेत खलाटे",
#     "BHOSALE ADVAIT ANIL": "अद्वैत भोसल",
#     "CHAVAN YASH SANTOSH": "यश चावन",
#     "PHALKE SAHIL SHARAD": "साहिल फालके",
#     "PATHAK MAHESH ANIL": "महेश पाठक",
#     "AGAWANE YASHRAJ VILAS": "यश्राज अगवाने",
#     "AMBHURE DIVYA DATTA": "दिव्या अम्भुरे",
#     "AMIT PATLE": "अमित पाटले",
#     "ATAR JUBER SAMID": "जूबर अटर",
#     "BANDEWAR PRATHAMESH SANTOSH": "प्रथमेश बंडewar",
#     "BANKAR VENKATESH SATISH": "वेंकटेश बांकर",
#     "BHOKARE ANIKET BALAJI": "अनिकेत भोकरे",
#     "BHOSALE RUSHIKESH SANTOSH": "रुषिकेश भोसल",
#     "BHUTEKAR JEENISHA SANJAY": "जिनीषा भुटेकर",
#     "CHAVAN LAXMAN ATMARAM": "लक्ष्मण चावन",
#     "CHAVAN PRANAV SATISH": "प्रणव चावन",
#     # Add all other students
# }

# # Keywords to detect Hindi/Hinglish intent
# HINDI_KEYWORDS = [
#     "batao", "bata", "mera attendance", "mujhe attendance", "उपस्थिति"
# ]

# def should_use_hindi(query: str) -> bool:
#     """
#     Detects if the query indicates Hindi intent
#     """
#     q = query.lower()
#     for kw in HINDI_KEYWORDS:
#         if kw in q:
#             return True
#     return False

# def get_attendance_response(student_name: str, percentage: str, status: str, user_query: str) -> str:
#     """
#     Returns fully proper Hindi response if query indicates Hindi/Hinglish
#     """
#     if should_use_hindi(user_query):
#         student_hi = ENGLISH_TO_HINDI_NAME.get(student_name, student_name)
#         status_hi = STATUS_HINDI_MAP.get(status, status)
#         return f"📊 {student_hi} की उपस्थिति → {percentage}% ({status_hi})"
#     else:
#         # English response
#         return f"📊 Attendance for {student_name} → {percentage}% ({status})"

# # Example usage
# if __name__ == "__main__":
#     queries = [
#         "मुझे जारद वैभव शाहाजी की उपस्थिति बताओ",
#         "what is the attendance of JARAD VAIBHAV SHAHAJI?",
#         "mera attendance batao jarad vaibhav shahaji"
#     ]

#     student = "JARAD VAIBHAV SHAHAJI"
#     percentage = "61.11"
#     status = "Prov. Detained"

#     for q in queries:
#         print("You:", q)
#         print("Bot:", get_attendance_response(student, percentage, status, q))
#         print("---")
"""
Generates multilingual responses for attendance queries.
Supports English, Hindi, and Hinglish queries.
"""

# --- Attendance status translation ---
STATUS_HINDI_MAP = {
    "Prov. Detained": "अस्थायी रूप से रोका गया",
    "Not Detained": "रोका नहीं गया"
}

# --- Student name mapping (English -> Hindi) ---
ENGLISH_TO_HINDI_NAME = {
    "JARAD VAIBHAV SHAHAJI": "जारद वैभव शाहाजी",
    "KHALATE ANIKET SATISH": "अनिकेत खलाटे",
    "BHOSALE ADVAIT ANIL": "अद्वैत भोसल",
    "CHAVAN YASH SANTOSH": "यश चावन",
    # Add remaining students here
}

# --- Keywords to detect Hindi/Hinglish queries ---
HINDI_KEYWORDS = ["batao", "bata", "mera attendance", "mujhe attendance", "उपस्थिति"]

def should_use_hindi(query: str) -> bool:
    q = query.lower()
    for kw in HINDI_KEYWORDS:
        if kw in q:
            return True
    return False

def get_attendance_response(student_name: str, percentage: str, status: str, user_query: str) -> str:
    if should_use_hindi(user_query):
        student_hi = ENGLISH_TO_HINDI_NAME.get(student_name, student_name)
        status_hi = STATUS_HINDI_MAP.get(status, status)
        return f"📊 {student_hi} की उपस्थिति → {percentage}% ({status_hi})"
    else:
        return f"📊 Attendance for {student_name} → {percentage}% ({status})"
