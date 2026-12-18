
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Load API key
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = "openai/gpt-oss-120b"

client = Groq(api_key=API_KEY) if API_KEY else None


def get_ai_response(chat_history):

    if client is None:
        return "API key not found. Please check your .env file."

    messages = [
        {
            "role": "system",
            "content": (
                "You are an intelligent academic study assistant. "
                "Explain concepts in simple language with examples. "
                "Help students prepare for exams and understand difficult topics. "
                "Use headings and bullet points when appropriate."
            )
        }
    ]

    messages.extend(chat_history)

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.7,
            max_completion_tokens=1500
        )

        return response.choices[0].message.content or "No response generated."

    except Exception as error:
        return f"AI Error: {str(error)}"
