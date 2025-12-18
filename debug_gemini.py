import google.generativeai as genai
import os
import sys
import traceback
from dotenv import load_dotenv

with open("debug_log.txt", "w") as log:
    log.write("Listing models...\n")

    try:
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
             log.write("Key missing\n")
        else:
            genai.configure(api_key=api_key)
            
            try:
                log.write("Fetching model list...\n")
                for m in genai.list_models():
                    if 'generateContent' in m.supported_generation_methods:
                        log.write(f"Model: {m.name}\n")
            except Exception as e:
                log.write(f"Error listing models: {e}\n")
                log.write(traceback.format_exc())

    except Exception:
        log.write("Top level error:\n")
        log.write(traceback.format_exc())
