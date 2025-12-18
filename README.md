# 📺 YouTube & Article to Infographic Generator

A powerful AI-powered tool that summarizes YouTube videos and articles, then transforms the key insights into stunning professional infographics. Built with **Streamlit** and powered by **Google Gemini 2.0**.

## ✨ Features

- **Content Summarization**: Instantly generates comprehensive summaries for:
  - **YouTube Videos**: Extracts transcripts automatically using `youtube-transcript-api`.
  - **Articles**: Scrapes web content using `Playwright` and `Trafilatura`.
- **Intelligent Summaries**: Provides titles, executive summaries, key points, and actionable takeaways.
- **Structured Infographic Design**: 
  - Visual configuration tool with granular control over structure, density, hierarchy, and style.
  - Generates deterministic, high-quality image generation prompts based on design theory.
- **AI Image Generation**: Uses **Gemini 2.0 Flash-Lite** for text reasoning and **Gemini 3 Pro Image Preview** for generating high-fidelity infographics.
- **Interactive UI**: Clean, responsive interface built with Streamlit.

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **AI/LLM**: Google Gemini (via `google-generativeai`)
- **Scraping**: Playwright, Trafilatura, YouTube Transcript API
- **Package Management**: uv

## 🚀 Setup & Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/arnavsinghtomar/Infographics.git
   cd Infographics
   ```

2. **Install dependencies**
   This project uses `uv` for fast dependency management.
   ```bash
   # Install uv if you haven't already
   pip install uv
   
   # Sync dependencies
   uv sync
   
   # Install Playwright browsers (required for article scraping)
   uv run playwright install chromium
   ```

3. **Configure Environment**
   Create a `.env` file in the root directory and add your Google Gemini API key:
   ```bash
   GOOGLE_API_KEY=your_gemini_api_key_here
   ```

4. **Run the Application**
   ```bash
   uv run streamlit run app.py
   ```

## 📖 Usage

1. **Select Source**: Choose between "YouTube Video" or "Article Link".
2. **Input URL**: Paste the link to the content you want to process.
3. **Summarize**: Click "Summarize" to get a detailed breakdown of the content.
4. **Design Infographic**: Use the "Infographic Configuration" panel to customize:
   - Structure (e.g., Timeline, Hub-and-spoke)
   - Visual Style (e.g., Flat, Isometric)
   - Tone & Density
5. **Generate**: Click "Generate Infographic" to create the final visual asset.

## 📄 License

[MIT License](LICENSE)
