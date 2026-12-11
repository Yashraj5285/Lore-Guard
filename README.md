<div align="center">

# 💠 LoreGuard AI
### *AI Screenplay Co-Writer & Continuity Engine*

[![Live App](https://shields.io)](https://streamlit.app)
[![Python](https://shields.io)](https://python.org)
[![Gemini](https://shields.io)](https://google.dev)
[![License](https://shields.io)](LICENSE)

**Write scripts faster without breaking your story world.**

</div>

<p align="center">
  <img src="assets/studio_preview.png" alt="LoreGuard AI Studio Preview" width="90%" style="border-radius: 12px; border: 1px solid #00F5D4;" />
</p>


---

## ✨ Key Highlights

* 🎬 **Multi-Branch Scene Synthesis:** Drafts parallel screenplay options with automatic Gemini model retry and fallback.
* 🔍 **Cited Continuity Auditor:** Scans scripts for plot holes and flags conflicts with exact Fact & Rule IDs (`F-001`, `R-001`).
* ⚡ **1-Click Canon Fixes:** Rewrites broken lines or locks newly discovered facts into `memory.json` instantly.
* 🕸️ **Interactive Lore Graph:** Maps characters, traits, and story timelines in a live visual SVG network.
* 📦 **Portable Story Universes:** Import or export custom `.json` worlds anytime with mobile-friendly HUD controls.

---

## 🧠 System Flow

```text
Draft Scene ─▶ Fact Extractor ─▶ Consistency Auditor ─▶ Memory Store
```

* **`app.py`** — Main Streamlit web interface and mobile HUD.
* **`ai_generator.py`** — Handles Gemini prompts and automatic fallback logic.
* **`fact_extractor.py`** — Parses raw scenes into structured canon facts.
* **`consistency_engine.py`** — Checks new drafts against saved rules and facts.

---

## 🚀 Quick Start (Linux / Mac)

```bash
git clone https://github.com
cd Lore-Guard
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="your-api-key"
streamlit run app.py
```

---

## 👥 Team & Collaborators

* 🚀 **Yashraj** — [@Yashraj5285](https://github.com)
* 🛠️ **Aditya Chakrabarty** — [@Adi-ai-lang](https://github.com)
* ⚡ **Arav Chakraborty** — [@Arc-Guy](https://github.com)
* 💡 **Koustubh Chowdhary** — [@koustubhchowdhary-bit](https://github.com)

---

<div align="center">
Built with ❤️ by **Yashraj, Aditya Chakrabarty, Arav Chakraborty & Koustubh Chowdhary**

🎧 Helpdesk & Support: [support.josh85@gmail.com](mailto:support.josh85@gmail.com) | 💼 Business & Projects: [ranayas2524N@gmail.com](mailto:ranayas2524N@gmail.com) · © 2026 LoreGuard AI. All Rights Reserved.
</div>
