# # app.py
# from flask import Flask, render_template, request, jsonify
# from nlu import detect_intent

# app = Flask(__name__)

# @app.route("/")
# def home():
#     return render_template("index.html")

# @app.route("/chat", methods=["POST"])
# def chat():
#     user_message = request.json["message"]
#     bot_response = detect_intent(user_message)
#     return jsonify({"response": bot_response})

# if __name__ == "__main__":
#     app.run(debug=True)
# app.py
from flask import Flask, render_template, request, jsonify
import traceback
import chatbot  # the module above

app = Flask(__name__, template_folder="templates", static_folder="static")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    try:
        payload = request.get_json(force=True)
        user_message = payload.get("message", "").strip()
        if not user_message:
            return jsonify({"response": "Please type something."})

        # get_response always returns a string (per chatbot.py)
        reply = chatbot.get_response(user_message)
        # ensure it's a string
        return jsonify({"response": str(reply)})
    except Exception as e:
        tb = traceback.format_exc()
        # Return error string (useful for debugging; remove details in production)
        return jsonify({"response": f"Server error: {e}\n{tb}"}), 500

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
