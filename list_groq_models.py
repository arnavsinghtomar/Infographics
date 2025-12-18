import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API")
if not api_key:
    print("No GROQ_API_KEY found in .env")
else:
    print(f"Key found: {api_key[:4]}...")
    client = Groq(api_key=api_key)
    try:
        models = client.models.list()
        print("Available Groq Models:")
        for m in models.data:
            print(f"- {m.id} (Context: {m.context_window if hasattr(m, 'context_window') else '?'})")
    except Exception as e:
        print(f"Error listing models: {e}")
