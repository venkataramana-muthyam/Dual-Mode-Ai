import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = "You are a helpful, concise assistant. Answer clearly."

def stream_chat_response(user_message: str, history: list = None):
    """Yields streamed tokens for ChatGPT mode using Gemini."""
    contents = []
    if history:
        for msg in history:
            role = "user" if msg["role"] == "user" else "model"
            contents.append({"role": role, "parts": [{"text": msg["content"]}]})
    
    contents.append({"role": "user", "parts": [{"text": user_message}]})

    try:
        response = client.models.generate_content_stream(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config={
                "system_instruction": SYSTEM_PROMPT,
                "temperature": 0.7,
            }
        )
        for chunk in response:
            if chunk.text:
                yield chunk.text
    except Exception as e:
        yield f"\n\n⚠️ **Error:** {str(e)}"