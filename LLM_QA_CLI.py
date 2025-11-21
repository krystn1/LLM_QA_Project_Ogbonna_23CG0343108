# LLM_QA_CLI.py
import os
import requests
import string
from dotenv import load_dotenv

# load GEMINI_API_KEY from your .env file (local use)
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

def preprocess(text):
    """Lowercase, remove punctuation, tokenize."""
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

def main():
    print("\n=== LLM Question Answering CLI ===")
    question = input("Enter your question: ")
    processed = preprocess(question)

    print("\nProcessed question:", processed)
    answer = call_gemini(processed)

    print("\nLLM Answer:\n", answer)

if __name__ == "__main__":
    main()