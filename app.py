import random
import time

from flask import Flask, render_template, request, jsonify
from chatbot_engine import FAQChatbot

app = Flask(__name__)
bot = FAQChatbot()

# Simulated "thinking" delay so responses feel natural rather than instant.
MIN_RESPONSE_DELAY = 1.0
MAX_RESPONSE_DELAY = 2.0


@app.route("/")
def index():
    suggestions = ["Hi"] + bot.list_faqs()[:5]
    return render_template("index.html", suggestions=suggestions)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    result = bot.get_response(user_message)

    # Small artificial delay (1-2s) so the reply feels considered rather
    # than instantaneous. The frontend's typing indicator covers this time.
    time.sleep(random.uniform(MIN_RESPONSE_DELAY, MAX_RESPONSE_DELAY))

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5000)