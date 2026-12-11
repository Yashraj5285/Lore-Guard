# 💠 LoreGuard AI

An interactive screenplay co-writer and story continuity engine built by a 4-member student team using Python, Streamlit, and Google Gemini.

🌐 **Live App:** https://streamlit.app

## ✨ Key Features

* **Multi-Branch Scene Synthesis:** Generates parallel screenplay scenes with automatic Gemini model retry and fallback (`gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`, `gemini-3-flash-preview`).
* **Canon Continuity Auditor:** Extracts facts from scripts, flags plot or character contradictions, and calculates a real-time integrity score.
* **One-Click Canon Locking:** Approve extracted candidate facts directly from diagnostic reports into `memory.json`.
* **Neural Lore Graph:** Interactive SVG network visualizing characters, traits, and established facts.
* **1-Click Sample Story World:** Pre-loaded Kolkata Noir Mystery universe so new visitors can test contradiction checks immediately.
* **Mobile-Ready Cyber-HUD:** Responsive dark-mode UI with a top quick-navigation bar, `@st.cache_data` / `@st.cache_resource` caching, and `st.secrets` key management.

## 🚀 Run Locally

```bash
git clone https://github.com
cd Lore-Guard
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="your-api-key-here"
streamlit run app.py
```
