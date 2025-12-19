#!/usr/bin/env python3
import os
import sys
import argparse
from dotenv import load_dotenv
from youtube_transcript_api import YouTubeTranscriptApi
import google.generativeai as genai
from playwright.sync_api import sync_playwright
import trafilatura
from PIL import Image
import io

# Force unbuffered output
sys.stdout.reconfigure(line_buffering=True)

# --- Configuration ---
# Default fallback models if not specified
DEFAULT_TEXT_MODEL = "gemini-2.0-flash-lite"
DEFAULT_IMAGE_MODEL = "models/gemini-3-pro-image-preview"

def extract_video_id(url):
    """Extracts the video ID from a YouTube URL."""
    if "v=" in url:
        return url.split("v=")[1].split("&")[0]
    elif "youtu.be/" in url:
        return url.split("youtu.be/")[1].split("?")[0]
    # Handle other formats if necessary, or assume raw ID
    return url

def get_transcript(video_id):
    """Fetches the transcript for the given video ID.
    Returns:
        tuple: (transcript_text, error_message)
    """
    try:
        # Instantiate the API (v1.2.3+)
        ytt_api = YouTubeTranscriptApi()
        
        # Use fetch directly, which uses default language selection (en)
        # It returns a list-like object of snippets
        full_transcript = ytt_api.fetch(video_id)
        
        # Combine text parts into one string
        # Note: newer version returns objects with .text attribute, not dicts
        transcript_text = " ".join([entry.text for entry in full_transcript])
        return transcript_text, None
    except Exception as e:
        error_msg = str(e)
        if "Subtitles are disabled for this video" in error_msg:
             return None, "This video does not have subtitles/transcripts enabled."
        if "Could not retrieve a transcript" in error_msg:
             return None, "Could not retrieve transcript. The video might be age-restricted or private."
        
        print(f"Error extracting transcript: {e}")
        return None, f"Error extracting transcript: {e}"

def extract_article_content(url):
    """Extracts text content using Playwright (fetch) usually, with a robust fallback to basic Trafilatura."""
    html_content = ""
    
    # 1. Try Playwright (Best for JS sites)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_extra_http_headers({
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            })
            page.goto(url, timeout=20000, wait_until="domcontentloaded")
            html_content = page.content()
            browser.close()
    except Exception as pw_error:
        print(f"Playwright failed ({pw_error}), falling back to standard fetch.")
        
    # 2. Extract with Trafilatura
    # If html_content is empty (playwright failed), pass URL directly to trafilatura fetch
    try:
        if html_content:
            text = trafilatura.extract(html_content, include_comments=False, include_tables=False)
        else:
            downloaded = trafilatura.fetch_url(url)
            text = trafilatura.extract(downloaded, include_comments=False, include_tables=False)
            
        if not text:
            return None, "Could not extract main text content."
            
        return text, None
        
    except Exception as e:
        return None, f"Error extracting article: {e}"

def summarize_transcript(transcript_text, model_name=None):
    """Summarizes the transcript using the configured model (Groq or Gemini)."""
    if model_name is None:
        model_name = DEFAULT_TEXT_MODEL
    
    base_prompt = """
Instructions:
1. Identify the main topic and purpose of the video.
2. Extract the key ideas, arguments, and insights.
3. Remove filler words, repetitions, and irrelevant chatter.
4. Preserve technical accuracy and important terminology.
5. Rewrite the content in a professional, neutral, and well-structured tone.
6. Do NOT add information that is not present in the transcript.
7. Do NOT reference timestamps, speakers, or the transcript itself.

Output Format:
- Title (1 concise line)
- Executive Summary (3–5 sentences)
- Key Points (bullet points, ordered logically)
- Actionable Takeaways (if applicable; otherwise omit)

Keep the summary concise, readable, and suitable for:
- Documentation
- Knowledge bases
- Study notes
- Professional reports

Transcript:
"""
    
    # --- GEMINI Logic ---
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY not found in environment variables.")
        return None, "GOOGLE_API_KEY not found in environment variables."

    genai.configure(api_key=api_key)
    
    try:
        model = genai.GenerativeModel(model_name)
        
        prompt = f"{base_prompt}\n\nTranscript:\n{transcript_text}"
        # Low temperature for factual summarization
        response = model.generate_content(prompt, generation_config={"temperature": 0.2})
        
        usage = {}
        if hasattr(response, 'usage_metadata'):
             usage = {
                 'prompt_token_count': response.usage_metadata.prompt_token_count,
                 'candidates_token_count': response.usage_metadata.candidates_token_count,
                 'total_token_count': response.usage_metadata.total_token_count
             }
        
        return response.text, usage
    except Exception as e:
        error_msg = f"Error generating summary: {e}"
        print(error_msg)
        return None, error_msg

def generate_infographic_prompt(summary_text, visual_style, model_name=None, include_logo_placeholder=False):
    """Generates a detailed image prompt using the configured model (Groq or Gemini)."""
    if model_name is None:
        model_name = DEFAULT_TEXT_MODEL

    system_prompt = f"""
    Act as a world-class prompt engineer for state-of-the-art AI image generators.
    
    GOAL: Convert the provided summary into a highly effective image generation prompt for an infographic.
    
    INPUTS:
    - SUMMARY: {summary_text}
    - STYLE: {visual_style}
    
    GUIDELINES FOR THE PROMPT YOU WRITE:
    1. **Visual Structure**: Define a clear layout (e.g., "Centralized hub with radiating spokes," "Vertical timeline," "Comparison split-screen").
    2. **Style Keywords**: Use professional design terms. Align strictly with user's STYLE.
    3. **Color Palette**: Specify hex codes or specific color names if implied by the style.
    4. **Key Elements**: Describe 3-4 distinct visual icons or charts that represent the KEY IDEAS.
    5. **Text Constraints**: LIMIT visible text to just the MAIN TITLE and 2-3 brief subheaders. Put exact text in quotes (e.g., title text "THE TITLE"). AI struggles with small body text, so focus on visual representation.
    
    OUTPUT FORMAT:
    Return ONLY the final prompt string. Do not include labels like "Prompt:" or typical chat conversation.
    """
    
    if include_logo_placeholder:
        system_prompt = system_prompt.replace(
            "INPUTS:", 
            "INPUTS:\n    - LAYOUT CONSTRAINT (NEGATIVE SPACE): You MUST use a Left-Aligned Header layout. The Main Title and Subtitles must be on the TOP LEFT. The TOP RIGHT corner (approx 20% width) must be left COMPLETELY EMPTY as negative space (background color only). Do NOT draw any boxes, panels, frames, or containers in the top right. It must be seamless background. This is crucial for a post-process overlay."
        )

    # --- GEMINI Logic ---
    api_key = os.getenv("GOOGLE_API_KEY")
    genai.configure(api_key=api_key)
    
    try:
        model = genai.GenerativeModel(model_name)
        # Moderate temperature for creative but controlled prompt engineering
        response = model.generate_content(system_prompt, generation_config={"temperature": 0.4})
        
        usage = {}
        if hasattr(response, 'usage_metadata'):
             usage = {
                 'prompt_token_count': response.usage_metadata.prompt_token_count,
                 'candidates_token_count': response.usage_metadata.candidates_token_count,
                 'total_token_count': response.usage_metadata.total_token_count
             }

        return response.text, usage
    except Exception as e:
        print(f"Error generating image prompt: {e}")
        return None, None

def generate_infographic_image(image_prompt, model_name=DEFAULT_IMAGE_MODEL):
    """Generates an infographic image using the specified model. 
    NOTE: Always uses Gemini/Imagen as Groq is text-only."""
    
    api_key = os.getenv("GOOGLE_API_KEY")
    genai.configure(api_key=api_key)
    
    try:
        model = genai.GenerativeModel(model_name)
        # For image generation models in the Gemini family, we usually send the prompt
        # and expect the response to contain the image data.
        response = model.generate_content(image_prompt)
        
        # Check if we have a valid response structure for images
        usage = {}
        if hasattr(response, 'usage_metadata'):
             usage = {
                 'prompt_token_count': response.usage_metadata.prompt_token_count,
                 'candidates_token_count': response.usage_metadata.candidates_token_count,
                 'total_token_count': response.usage_metadata.total_token_count
             }

        # This implementation assumes the standard behavior where parts contain the image
        if response.parts:
            return response.parts[0], usage # Return the part containing the image
        else:
            print("No parts in response from image generation.")
            return None, None
            
    except Exception as e:
        print(f"Error generating image with model '{model_name}': {e}")
        return None, None

def overlay_logo(base_image_bytes, logo_file_buffer):
    """
    Overlays a logo onto the base image in the top-right corner.
    
    Args:
        base_image_bytes (bytes): The main infographic image data.
        logo_file_buffer (BytesIO): The uploaded logo file buffer.
        
    Returns:
        bytes: The combined image as PNG bytes.
    """
    try:
        # Load images
        base_img = Image.open(io.BytesIO(base_image_bytes)).convert("RGBA")
        logo_img = Image.open(logo_file_buffer).convert("RGBA")
        
        # Calculate resize for logo to fit loosely within 320x160 relative to 1080p
        # 320/1920 ~= 0.166 width
        # 160/1080 ~= 0.148 height
        base_w, base_h = base_img.size
        logo_w, logo_h = logo_img.size
        
        max_logo_w = int(base_w * 0.16)
        max_logo_h = int(base_h * 0.14)
        
        # Maintain aspect ratio
        ratio = min(max_logo_w / logo_w, max_logo_h / logo_h)
        new_size = (int(logo_w * ratio), int(logo_h * ratio))
        logo_img = logo_img.resize(new_size, Image.Resampling.LANCZOS)
        
        # Calculate Position (Top Right with padding)
        padding = int(base_w * 0.02) # 2% padding
        x_pos = base_w - new_size[0] - padding
        y_pos = padding
        
        # Overlay
        base_img.paste(logo_img, (x_pos, y_pos), logo_img)
        
        # Convert back to bytes
        output_buffer = io.BytesIO()
        base_img.save(output_buffer, format="PNG")
        return output_buffer.getvalue()
        
    except Exception as e:
        print(f"Error overlaying logo: {e}")
        return base_image_bytes # Return original on failure

def main():
    parser = argparse.ArgumentParser(description="YouTube Video Summarizer Pipeline")
    parser.add_argument("url", nargs="?", help="YouTube Video URL")
    args = parser.parse_args()

    url = args.url
    if not url:
        # Interactive mode
        print("Enter YouTube Video URL:")
        url = input().strip()

    if not url:
        print("No URL provided. Exiting.")
        return

    video_id = extract_video_id(url)
    print(f"Processing video ID: {video_id}...")
    print(f"Using Text Model: {DEFAULT_TEXT_MODEL}")

    print("Extracting transcript...")
    transcript, error = get_transcript(video_id)
    
    if transcript:
        print(f"Transcript extracted successfully. (Length: {len(transcript)} chars)")
        print(f"Summarizing...")
        summary, usage = summarize_transcript(transcript)
        
        if summary:
            print("\n--- Summary ---\n")
            print(summary)
            if usage:
                print(f"\nToken Usage: {usage}")
            print("\n----------------\n")
        else:
            print("Failed to generate summary.")
    else:
        print(f"Failed to extract transcript. Reason: {error}")

if __name__ == "__main__":
    main()
