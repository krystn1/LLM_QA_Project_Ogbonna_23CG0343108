# app.py
from flask import Flask, request, jsonify, render_template
import os
import requests
import string

app = Flask(__name__)
API_KEY = os.getenv("GEMINI_API_KEY")

def preprocess(text):
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))
    tokens = text.split()
    return " ".join(tokens)

def call_gemini(prompt):
    if not API_KEY:
        return "ERROR: GEMINI_API_KEY not configured."

    # Updated model
    url = "https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent"

    payload = {
        "contents": [
            {"parts": [{"text": prompt}]}
        ]
    }

    try:
        response = requests.post(
            f"{url}?key={API_KEY}",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=15
        )
        response.raise_for_status()
        data = response.json()

        return (
            data.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "No output returned.")
        )

    except requests.exceptions.RequestException as e:
        return f"API call failed: {e}"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    question = data.get("question", "")
    processed = preprocess(question)
    answer = call_gemini(processed)

    return jsonify({
        "original_question": question,
        "processed_question": processed,
        "answer": answer
    })

if __name__ == "__main__":
    app.run(debug=True)