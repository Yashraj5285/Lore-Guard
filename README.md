<div align="center">

# 💠 LoreGuard AI
### *AI Screenplay Co-Writer & Continuity Engine*

[![Live Demo](https://shields.io)](https://streamlit.app)
[![Python](https://shields.io)](https://python.org)
[![Gemini](https://shields.io)](https://google.dev)
[![License](https://shields.io)](LICENSE)

**Write scripts faster without breaking your story world.**

</div>

---

## ✨ Key Highlights

* 🎬 **Parallel Scene Drafting:** Generates multiple script options using automatic Gemini model fallback.
* 🔍 **Cited Continuity Checks:** Scans scripts for plot holes and flags conflicts with exact Fact & Rule IDs.
* ⚡ **1-Click Canon Fixes:** Rewrites broken lines or locks new discoveries into `memory.json` instantly.
* 🕸️ **Interactive Lore Graph:** Maps characters, traits, and timelines in a live visual network.
* 📦 **Portable Story Universes:** Import or export custom `.json` worlds anytime.

---

## 🧠 How It Works

```text
Draft Scene ─▶ Fact Extractor ─▶ Consistency Auditor ─▶ Memory Store
```

* **`app.py`** — Main Streamlit web interface and mobile HUD.
* **`ai_generator.py`** — Handles Gemini prompts and automatic retry logic.
* **`fact_extractor.py`** — Pulls structured canon details from raw scenes.
* **`consistency_engine.py`** — Audits drafts against saved rules and facts.

---

## 🚀 Run on Linux / Mac

```bash
git clone https://github.com
cd Lore-Guard
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="your-api-key"
streamlit run app.py
```

---

<div align="center">
Built with ❤️ by the LoreGuard Student Team
</div>
