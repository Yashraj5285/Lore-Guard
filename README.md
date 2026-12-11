# 💠 LoreGuard AI

**LoreGuard AI** is an interactive storytelling and screenplay co-writer powered by Google Gemini and a deterministic story-memory engine. It helps writers and world-builders generate multi-branch scenes while automatically detecting character and plot contradictions against an established canon vault.

🌐 **Live App:** [https://streamlit.app](https://streamlit.app)

---

## ✨ Key Features

* **Screenplay Synthesizer:** Generates multiple narrative branches from a scene prompt and genre using `gemini-3.5-flash-lite`.
* **Canon Lore Vault (`memory.json`):** Stores character bios, personality traits, world rules, and established facts.
* **Deterministic Consistency Engine:** Extracts facts and actions from generated or pasted scripts and flags continuity contradictions with an integrity score.
* **Cyber-HUD Interface:** Custom dark-mode Streamlit interface with glassmorphism panels and interactive branch inspection.

---

## 🛠️ Tech Stack

* **Frontend:** Python, Streamlit (Custom CSS HUD)
* **AI Engine:** Google GenAI SDK (`gemini-3.5-flash-lite`), Pydantic
* **Core Logic:** Deterministic rule & schema validation (`consistency_engine.py`, `lore_guard.py`, `fact_extractor.py`)

---

## 🚀 Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd LoreGuard-AI
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Set your Gemini API key and launch:**
   ```bash
   export GEMINI_API_KEY="your-api-key-here"
   export GEMINI_MODEL="gemini-3.5-flash-lite"
   streamlit run app.py
   ```
