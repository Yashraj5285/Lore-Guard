# LoreGuard AI

[![CI Status](https://github.com)](https://github.com)

An AI screenplay co-writer and continuity auditor built with Python, Streamlit, and Google Gemini.

**Live Demo:** https://streamlit.app

## Features
- **Parallel Scene Generation:** Drafts multiple scene options with automatic model fallback.
- **Continuity Auditing:** Extracts script facts and flags contradictions with cited IDs.
- **One-Click Fixes:** Rewrites conflicting lines or saves new facts to memory.
- **Lore Visualization:** Displays story timelines and character networks.

## Architecture
1. `app.py` handles the Streamlit interface and user sessions.
2. `ai_generator.py` manages Gemini API calls and fallback logic.
3. `fact_extractor.py` parses scenes into structured canon entries.
4. `consistency_engine.py` checks new drafts against `memory.json`.

## Local Setup (Linux)
```bash
git clone https://github.com
cd Lore-Guard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="your-api-key"
streamlit run app.py
```

## Testing
```bash
pytest
```
