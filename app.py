import streamlit as st
import pipeline
import os

# Page configuration
st.set_page_config(
    page_title="YouTube Summarizer",
    page_icon="📺",
    layout="centered"
)

# Custom CSS for aesthetics
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        background-color: #FF0000;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #CC0000;
        color: white;
    }
    .summary-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
    }
    h1 {
        text-align: center;
        color: #333;
    }
    .reportview-container .main .block-container {
        padding-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)



# Sidebar: Settings (Simplified)
with st.sidebar:
    st.header("⚙️ Settings")
    # Only expose temperature, hide complex model choices
    temperature = st.slider("Creativity (Temperature)", min_value=0.0, max_value=1.0, value=0.3, step=0.1)
    st.markdown("---")

st.title("📺 YouTube Video Summarizer")
st.write("Enter a YouTube video URL below to generate a concise summary using AI.")

# Input section
st.markdown("### Choose Content Source")
source_type = st.radio("Source:", ("YouTube Video", "Article Link"), horizontal=True)

# Initialize session state variables
if "summary" not in st.session_state:
    st.session_state.summary = None
if "video_id" not in st.session_state:
    st.session_state.video_id = None
if "article_url" not in st.session_state:
    st.session_state.article_url = None
if "infographic_image_data" not in st.session_state:
    st.session_state.infographic_image_data = None
if "infographic_prompt" not in st.session_state:
    st.session_state.infographic_prompt = None
if "token_usage" not in st.session_state:
    st.session_state.token_usage = [] # List of dicts: {'step': str, 'usage': dict}

url = ""
if source_type == "YouTube Video":
    url = st.text_input("YouTube URL", placeholder="https://www.youtube.com/watch?v=...")
else:
    url = st.text_input("Article URL", placeholder="https://example.com/article-slug")

if st.button("Summarize"):
    if url:
        with st.spinner(f"Processing {source_type}..."):
            # Reset previous data
            st.session_state.summary = None
            st.session_state.infographic_image_data = None
            st.session_state.infographic_prompt = None
            st.session_state.token_usage = []
            
            transcript_text = None
            error = None
            
            if source_type == "YouTube Video":
                # 1. Extract Video ID
                video_id = pipeline.extract_video_id(url)
                st.session_state.video_id = video_id
                st.session_state.article_url = None
                
                # 2. Get Transcript
                transcript_text, error = pipeline.get_transcript(video_id)
            else:
                # Article Mode
                st.session_state.video_id = None
                st.session_state.article_url = url
                
                # Extract Article text
                transcript_text, error = pipeline.extract_article_content(url)

            # 3. Process Content
            status_text = st.empty()
            
            if transcript_text:
                status_text.info(f"Content extracted ({len(transcript_text)} chars). Summarizing...")
                
                # 4. Summarize (Using default models)
                summary, usage = pipeline.summarize_transcript(transcript_text)
                
                if summary:
                    status_text.success("Done!")
                    st.session_state.summary = summary
                    if usage:
                        st.session_state.token_usage.append({'step': 'Summary Generation', 'usage': usage})
                else:
                    # usage contains the error message in this case
                    status_text.error(f"Failed to generate summary: {usage}")
            else:
                status_text.error(f"Failed to extract content: {error}")

    else:
        st.warning("Please enter a valid URL.")

# Display Results if available
if st.session_state.video_id:
    st.image(f"https://img.youtube.com/vi/{st.session_state.video_id}/0.jpg", use_container_width=True)
elif st.session_state.article_url and st.session_state.summary:
    st.markdown(f"**Source:** [{st.session_state.article_url}]({st.session_state.article_url})")

if st.session_state.summary:
    st.markdown("### 📝 Summary")
    st.markdown(f'<div class="summary-box">{st.session_state.summary}</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### 🎨 Create Infographic")
    
    # Infographic Section
    # Infographic Section
    st.markdown("### 🎨 Infographic Configuration")
    
    with st.expander("Layout & Structure Options", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            structure = st.selectbox(
                "1. Infographic Structure",
                ["Vertical flow (top to bottom narrative)",
                 "Horizontal flow (left to right process)",
                 "Radial / hub-and-spoke",
                 "Grid / panel-based",
                 "Split comparison (A vs B)",
                 "Central hero with supporting sections",
                 "Map-centric layout",
                 "Timeline (linear or stepped)",
                 "Cause → effect chain"]
            )
            
            density = st.selectbox(
                "2. Information Density",
                ["Low (large visuals, minimal text)",
                 "Medium (balanced visuals and labels)",
                 "High (compact, information-rich)"]
            )
            
            sections = st.selectbox(
                "3. Number of Sections",
                ["3 sections",
                 "4 sections",
                 "5 sections",
                 "6+ sections"]
            )
            
            hierarchy = st.selectbox(
                "4. Visual Hierarchy Emphasis",
                ["Strong central focus",
                 "Equal emphasis across sections",
                 "Start-to-end narrative emphasis",
                 "Top-heavy headline-driven emphasis",
                 "Data-first emphasis"]
            )

        with col2:
            style = st.selectbox(
                "5. Graphic / Icon Style",
                ["Flat vector icons",
                 "Minimal line icons",
                 "Illustrative editorial style",
                 "Isometric",
                 "Data-visualization focused (charts, arrows, maps)"]
            )
            
            text_complexity = st.selectbox(
                "6. Text Complexity",
                ["Headlines only",
                 "Short labels (1–5 words)",
                 "Caption-style short sentences",
                 "Dense text blocks (discouraged)"]
            )
            
            tone = st.selectbox(
                "7. Tone / Mood",
                ["Professional / policy",
                 "Neutral / analytical",
                 "Bold / high-contrast",
                 "Minimal / clean",
                 "Dark mode",
                 "Light mode"]
            )
            
            data_rep = st.selectbox(
                "8. Data Representation Preference",
                ["Icons with labels",
                 "Charts",
                 "Maps",
                 "Arrows and flows",
                 "Mixed representation"]
            )

    usage_context = st.selectbox(
        "9. Intended Usage Context",
        ["Social media",
         "Presentation slide",
         "Research report",
         "Website embed"]
    )

    # Branding Option
    with st.expander("✨ Branding & Customization"):
        uploaded_logo = st.file_uploader(
            "Upload Brand Logo", 
            type=['png'], 
            help="Optional: Upload a transparent PNG logo to automatically overlay it on the top-right corner."
        )
    
    # Construct the visual style string from the structured inputs
    visual_style = (
        f"Structure: {structure}. "
        f"Density: {density}. "
        f"Sections: {sections}. "
        f"Hierarchy: {hierarchy}. "
        f"Style: {style}. "
        f"Text Complexity: {text_complexity}. "
        f"Tone: {tone}. "
        f"Data Representation: {data_rep}. "
        f"Context: {usage_context}."
    )
    
    if st.button("Generate Infographic"):
        if True: # visual_style is always generated now
            with st.spinner("Designing infographic... (This may take a moment)"):
                # 1. Generate Prompt
                has_logo = uploaded_logo is not None
                image_prompt, usage_prompt = pipeline.generate_infographic_prompt(
                    st.session_state.summary, 
                    visual_style, 
                    include_logo_placeholder=has_logo
                )
                st.session_state.infographic_prompt = image_prompt
                if usage_prompt:
                    st.session_state.token_usage.append({'step': 'Prompt Engineering', 'usage': usage_prompt})
                
                # 2. Generate Image
                if image_prompt:
                    image_part, usage_image = pipeline.generate_infographic_image(image_prompt)
                    if usage_image:
                        st.session_state.token_usage.append({'step': 'Image Generation', 'usage': usage_image})
                    
                    if image_part:
                         # Store binary data if possible to ensure persistence
                        if hasattr(image_part, 'inline_data'):
                            image_data = image_part.inline_data.data
                            
                            # 3. Overlay Logo if provided
                            if has_logo:
                                with st.spinner("Applying branding..."):
                                    image_data = pipeline.overlay_logo(image_data, uploaded_logo)
                            
                            st.session_state.infographic_image_data = image_data # Store final bytes
                        elif hasattr(image_part, 'file_uri'):
                             # Not ideal for session state mostly, but workable
                            st.session_state.infographic_image_data = image_part.file_uri
                        else:
                            st.warning(f"Unknown image format: {type(image_part)}")
                    else:
                        st.error("Failed to generate image (no data returned).")

                else:
                    st.error("Failed to generate image prompt.")

    # Render Infographic if it exists in session state
    if st.session_state.infographic_image_data:
        st.markdown("### 🖼️ Final Infographic")
        if st.session_state.infographic_prompt:
            with st.expander("View Generation Prompt"):
                st.caption(st.session_state.infographic_prompt)
        
        try:
            # Check if it looks like bytes (inline_data.data is bytes)
            if isinstance(st.session_state.infographic_image_data, (bytes, bytearray)):
                st.image(st.session_state.infographic_image_data, caption="Generated Infographic", use_container_width=True)
                
                # Production Feature: Download Button
                st.download_button(
                    label="⬇️ Download Infographic",
                    data=st.session_state.infographic_image_data,
                    file_name="infographic.png",
                    mime="image/png",
                    use_container_width=True
                )
                
            # Check if it's a string (URL)
            elif isinstance(st.session_state.infographic_image_data, str):
                 st.image(st.session_state.infographic_image_data, caption="Generated Infographic", use_container_width=True)
        except Exception as e:
            st.error(f"Error displaying stored image: {e}")
            
    # Summary Download
    if st.session_state.summary:
        st.sidebar.markdown("---")
        st.sidebar.download_button(
            label="⬇️ Download Summary",
            data=st.session_state.summary,
            file_name="summary.md",
            mime="text/markdown"
        )

# Sidebar: API Usage Stats
with st.sidebar:
    st.header("📊 Token Monitor")
    
    if st.session_state.token_usage:
        total_input = 0
        total_output = 0
        total_tokens = 0
        
        for item in st.session_state.token_usage:
            step = item['step']
            usage = item['usage']
            
            with st.expander(step, expanded=True):
                st.write(f"**Input:** {usage.get('prompt_token_count', 0)}")
                st.write(f"**Output:** {usage.get('candidates_token_count', 0)}")
                st.write(f"**Total:** {usage.get('total_token_count', 0)}")
            
            total_input += usage.get('prompt_token_count', 0)
            total_output += usage.get('candidates_token_count', 0)
            total_tokens += usage.get('total_token_count', 0)
            
        st.markdown("---")
        st.metric("Total Input Tokens", total_input)
        st.metric("Total Output Tokens", total_output)
        st.metric("Grand Total", total_tokens)
    else:
        st.info("No API calls made yet.")

# Footer
st.markdown("---")
st.caption(f"Powered by Gemini 2.0 Flash-Lite & Gemini Image Preview | Temp: {temperature}")
