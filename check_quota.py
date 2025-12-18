import google.generativeai as genai
import os
from dotenv import load_dotenv
import time

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=api_key)

models_to_test = ["gemini-2.0-flash-lite", "gemini-1.5-flash"]

print("--- Quota Check ---")
for model_name in models_to_test:
    print(f"\nTesting {model_name}...")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Reply with 'OK' if you can read this.")
        print(f"Status: SUCCESS. Response: {response.text.strip()}")
    except Exception as e:
        print(f"Status: FAILED.")
        print(f"Error Message: {e}")
        error_str = str(e)
        if "429" in error_str:
            print(">> DIAGNOSIS: 429 - Too Many Requests. You have likely hit the rate limit.")
        elif "400" in error_str and "API_KEY_INVALID" in error_str:
             print(">> DIAGNOSIS: Invalid API Key.")
        elif "404" in error_str:
             print(">> DIAGNOSIS: Model not found (check access or region).")
