# Flask Customer Service Chatbot

A small Flask application with a `/chat` endpoint that accepts a customer message, classifies the message intent with an AI language model API when configured, and returns a simple customer-service response.

## Features

- `POST /chat` JSON endpoint
- OpenAI-based intent detection through `OPENAI_API_KEY`
- Local keyword fallback for development without API credentials
- Basic validation and error handling
- Local Flask development server

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add your OpenAI API key to `.env` or export it in your shell:

```bash
export OPENAI_API_KEY="your-api-key"
export OPENAI_MODEL="gpt-4o-mini"
```

The app still works without an API key by using the local fallback intent detector.

## Run Locally

```bash
python app.py
```

The server runs at:

```text
http://127.0.0.1:5000
```

## Test the Chat Endpoint

```bash
curl -X POST http://127.0.0.1:5000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is your return policy?"}'
```

Example response:

```json
{
  "intent": "faq",
  "response": "This is a FAQ response."
}
```

## Push to GitHub

```bash
git init
git add .
git commit -m "Create Flask customer service chatbot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Replace `YOUR_USERNAME` and `YOUR_REPOSITORY` with your GitHub account and repository name.
