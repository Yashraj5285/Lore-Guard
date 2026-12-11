[![LoreGuard CI](https://github.com)](https://github.com)

# 💠 LoreGuard AI

An interactive screenplay co-writer and story continuity engine built by a 4-member student team using Python, Streamlit, and Google Gemini.

🌐 **Live App:** https://streamlit.app

## ✨ Key Features

* **Multi-Branch Scene Synthesis:** Generates parallel screenplay scenes with automatic Gemini model retry and fallback (`gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`, `gemini-3-flash-preview`).
* **Cited Canon Continuity Auditor:** Extracts facts from scripts, flags contradictions with exact Fact/Rule ID citations (`📌 F-001`, `📌 R-001`), and renders a side-by-side Canon vs. Draft view.
* **1-Click Auto-Fix & Canon Locking:** Rewrites only conflicting lines to match canon or locks newly discovered candidate facts into `memory.json` with a single click.
* **Scene Timeline & Neural Lore Graph:** Tracks committed scenes across your story timeline and visualizes characters, traits, and facts in an interactive SVG network.
* **Portable Story Universes & Mobile HUD:** Export/import custom `.json` universes, load a 1-click sample mystery world, and navigate seamlessly on mobile or desktop.

## 🚀 Run Locally

```bash
git clone https://github.com
cd Lore-Guard
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="your-api-key-here"
streamlit run app.py
```
