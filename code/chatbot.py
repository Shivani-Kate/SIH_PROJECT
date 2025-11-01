# from nlu import detect_intent
# from data_access import student_summary, get_timetable_by_subject

# print("Multilingual Chatbot ready! (type 'quit' to exit)")

# while True:
#     try:
#         user_input = input("You: ")
#         if user_input.lower().strip() == "quit":
#             print("Bot: Goodbye!")
#             break

#         result = detect_intent(user_input)
#         intent = result["intent"]
#         entities = result["entities"]

#         # ---------- Attendance ----------
#         if intent == "attendance":
#             if "student" not in entities:
#                 print("Bot: Please provide a student name.")
#             else:
#                 summary = student_summary(entities["student"])
#                 if summary:
#                     print(
#                         f"Bot: 📊 Attendance for {summary['student']} → "
#                         f"{summary['attendance']}% ({summary['status']})"
#                     )
#                 else:
#                     print(f"Bot: Sorry, no records found for {entities['student']}.")

#         # ---------- Timetable ----------
#         elif intent == "timetable":
#             if "subject" not in entities:
#                 print("Bot: Please provide a subject.")
#             else:
#                 records = get_timetable_by_subject(
#                     entities["subject"], entities.get("day")
#                 )
#                 if records:
#                     for rec in records:
#                         print(
#                             f"Bot: 📅 {rec['subject']} lecture on {rec['day']} "
#                             f"at {rec['time']} in {rec['room']}"
#                         )
#                 else:
#                     print("Bot: Sorry, no timetable records found.")

#         # ---------- Fallback ----------
#         else:
#             print("Bot: Sorry, I didn’t understand that. Can you rephrase?")

#     except KeyboardInterrupt:
#         print("\nBot: 👋 Goodbye!")
#         break


# # chatbot.py
# """
# Provides get_response(user_input) -> str for frontend (Flask).
# Keeps backward-compatible interactive console if run directly.
# """

# from nlu import detect_intent
# from data_access import student_summary, get_timetable_by_subject

# def get_response(user_input: str) -> str:
#     """
#     Takes raw user_input, calls NLU and data access, and ALWAYS returns a string reply.
#     Handles multiple shapes of detect_intent output (string, dict, tuple).
#     """
#     if not user_input or not str(user_input).strip():
#         return "Please type a message."

#     # Call NLU
#     nlu_out = detect_intent(user_input)

#     # If NLU already returned a string (some variants do), just forward
#     if isinstance(nlu_out, str):
#         return nlu_out

#     # If NLU returned a tuple (intent, entities)
#     if isinstance(nlu_out, (list, tuple)) and len(nlu_out) >= 2:
#         intent, entities = nlu_out[0], nlu_out[1]
#     # If NLU returned dict with intent/entities
#     elif isinstance(nlu_out, dict):
#         intent = nlu_out.get("intent") or nlu_out.get("type") or ""
#         entities = nlu_out.get("entities", {})
#     else:
#         return "Sorry, I didn't understand that."

#     intent = (intent or "").lower() if isinstance(intent, str) else ""

#     # ---------- Attendance ----------
#     if intent == "attendance":
#         student = entities.get("student") or entities.get("name")
#         date = entities.get("date")

#         if not student:
#             return "Please provide a student name."

#         # Query data_access
#         try:
#             summary = student_summary(student)
#         except Exception:
#             summary = None

#         if not summary:
#             return f"Sorry, no records found for {student}."

#         # Various possible summary shapes handled:
#         if isinstance(summary, dict):
#             # prefer present/absent if available
#             if "present" in summary and "absent" in summary:
#                 sname = summary.get("student", student)
#                 return f"📊 Attendance for {sname} → Present: {summary['present']}, Absent: {summary['absent']}"
#             # if CSV has a single overall percentage
#             if "attendance" in summary:
#                 sname = summary.get("student", student)
#                 return f"📊 Attendance for {sname} → {summary['attendance']}% ({summary.get('status','')})"
#             if "overall_percentage" in summary:
#                 sname = summary.get("student", student)
#                 return f"📊 Attendance for {sname} → {summary.get('overall_percentage')}%"
#         # fallback
#         return f"📊 Attendance for {student}: {summary}"

#     # ---------- Timetable ----------
#     if intent == "timetable":
#         subject = entities.get("subject")
#         day = entities.get("day")

#         if not subject:
#             return "Please provide a subject."

#         try:
#             records = get_timetable_by_subject(subject, day)
#         except Exception:
#             records = []

#         if not records:
#             return f"Sorry, no timetable records found for {subject}."

#         # Build readable multi-line reply
#         lines = []
#         for r in records:
#             s = r.get("subject", subject)
#             d = r.get("day", day or r.get("day", ""))
#             t = r.get("time", "")
#             room = r.get("room", "")
#             faculty = r.get("faculty", r.get("teacher", ""))
#             extra = f" (Faculty: {faculty})" if faculty else ""
#             lines.append(f"📅 {s} lecture on {d} at {t} in {room}{extra}")
#         return "\n".join(lines)

#     # ---------- Help / greetings ----------
#     if intent in ("greet", "hello", "hi"):
#         return "Hello! I can help with attendance and timetable queries."

#     if intent == "help":
#         return "Try: 'what is total attendance of <student name>' or 'when is <subject> lecture on <day>'."

#     # fallback
#     return "Sorry, I didn't understand that. Can you rephrase?"

# # Interactive loop if run directly
# if __name__ == "__main__":
#     print("🤖 Multilingual Chatbot ready! (type 'quit' to exit)")
#     while True:
#         try:
#             user_input = input("You: ").strip()
#             if user_input.lower() in ("quit", "exit", "bye", "goodbye"):
#                 print("Bot: 👋 Goodbye!")
#                 break
#             print("Bot:", get_response(user_input))
#         except KeyboardInterrupt:
#             print("\nBot: 👋 Goodbye!")
#             break
"""
Main chatbot interface.
Returns string responses for English, Hinglish, Hindi queries.
"""

from nlu import detect_intent
from data_access import student_summary, get_timetable_by_subject
from response import get_attendance_response

def get_response(user_input: str) -> str:
    if not user_input or not str(user_input).strip():
        return "Please type a message."

    nlu_out = detect_intent(user_input)

    if isinstance(nlu_out, dict):
        intent = nlu_out.get("intent", "")
        entities = nlu_out.get("entities", {})
    else:
        return "Sorry, I didn't understand that."

    intent = intent.lower() if isinstance(intent, str) else ""

    # ---------- Attendance ----------
    if intent == "attendance":
        student = entities.get("student")
        if not student:
            return "Please provide a student name."

        summary = student_summary(student)
        if not summary:
            return f"Sorry, no records found for {student}."

        # Use proper Hindi/English response
        percentage = summary.get("attendance") or summary.get("overall_percentage") or "N/A"
        status = summary.get("status") or "N/A"
        return get_attendance_response(student, percentage, status, user_input)

    # ---------- Timetable ----------
    if intent == "timetable":
        subject = entities.get("subject")
        day = entities.get("day")
        if not subject:
            return "Please provide a subject."
        records = get_timetable_by_subject(subject, day)
        if not records:
            return f"Sorry, no timetable records found for {subject}."
        lines = []
        for r in records:
            s = r.get("subject", subject)
            d = r.get("day", day or r.get("day", ""))
            t = r.get("time", "")
            room = r.get("room", "")
            faculty = r.get("faculty", r.get("teacher", ""))
            extra = f" (Faculty: {faculty})" if faculty else ""
            lines.append(f"📅 {s} lecture on {d} at {t} in {room}{extra}")
        return "\n".join(lines)

    # ---------- Greetings ----------
    if intent in ("greet", "hello", "hi"):
        return "Hello! I can help with attendance queries."

    # ---------- Fallback ----------
    return "Sorry, I didn't understand that. Can you rephrase?"

# --- Interactive console ---
if __name__ == "__main__":
    print("🤖 Multilingual Chatbot ready! (type 'quit' to exit)")
    while True:
        try:
            user_input = input("You: ").strip()
            if user_input.lower() in ("quit", "exit", "bye", "goodbye"):
                print("Bot: 👋 Goodbye!")
                break
            print("Bot:", get_response(user_input))
        except KeyboardInterrupt:
            print("\nBot: 👋 Goodbye!")
            break
