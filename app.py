import os

from flask import Flask, jsonify, request
from openai import OpenAI, OpenAIError
from dotenv import load_dotenv


load_dotenv()
app = Flask(__name__)


FAQ_RESPONSE = "This is a FAQ response."
ORDER_RESPONSE = "I can help you check your order status."
HUMAN_RESPONSE = "I will connect you with a customer service representative."
DEFAULT_RESPONSE = "Thanks for your message. How else can I help?"


def infer_intent_with_openai(message):
    """Ask the language model for a compact customer-service intent label."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {
                "role": "system",
                "content": (
                    "Classify the customer message into exactly one intent: "
                    "faq, order_status, human_agent, or unknown. "
                    "Return only the intent label."
                ),
            },
            {"role": "user", "content": message},
        ],
        temperature=0,
        max_tokens=10,
    )
    return response.choices[0].message.content.strip().lower()


def infer_intent_locally(message):
    """Simple fallback intent detector for local development without an API key."""
    normalized = message.lower()

    if any(word in normalized for word in ("faq", "question", "hours", "policy", "return")):
        return "faq"
    if any(word in normalized for word in ("order", "shipping", "delivery", "tracking")):
        return "order_status"
    if any(word in normalized for word in ("human", "agent", "representative", "support")):
        return "human_agent"
    return "unknown"


def determine_intent(message):
    try:
        return infer_intent_with_openai(message) or infer_intent_locally(message)
    except OpenAIError as exc:
        app.logger.warning("OpenAI request failed: %s", exc)
        return infer_intent_locally(message)


def response_for_intent(intent):
    responses = {
        "faq": FAQ_RESPONSE,
        "order_status": ORDER_RESPONSE,
        "human_agent": HUMAN_RESPONSE,
    }
    return responses.get(intent, DEFAULT_RESPONSE)


@app.post("/chat")
def chat():
    if not request.is_json:
        return jsonify({"error": "Request body must be JSON."}), 400

    data = request.get_json(silent=True)
    if not data or "message" not in data:
        return jsonify({"error": "JSON payload must include a 'message' field."}), 400

    message = data["message"]
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "'message' must be a non-empty string."}), 400

    intent = determine_intent(message.strip())
    return jsonify({"intent": intent, "response": response_for_intent(intent)})


@app.get("/")
def index():
    return jsonify({"status": "ok", "message": "Customer service chatbot is running."})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=True)
