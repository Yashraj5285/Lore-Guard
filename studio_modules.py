from __future__ import annotations
import json
import html
import re
from datetime import datetime
from pathlib import Path
import streamlit as st

from ai_generator import generate_alternative_endings, generate_plot_beats
from lore_guard import audit_lore

ARCHIVE_DIR = Path(__file__).parent / "manuscript_archive"

STAGES = [
    ("introduction", "01 // Introduction", "Establish the protagonist, setting, and everyday world rules."),
    ("inciting_incident", "02 // Inciting Incident", "The catalyst event that disrupts equilibrium."),
    ("rising_action", "03 // Rising Action", "Escalating obstacles, betrayals, and deepening stakes."),
    ("climax", "04 // Climax", "The decisive confrontation where everything is on the line."),
    ("falling_action", "05 // Falling Action", "Immediate aftermath and consequences of the climax."),
    ("resolution", "06 // Resolution", "The new normal and final emotional resonance."),
]


def _user_archive_dir() -> Path:
    user = st.session_state.get("current_user") or "guest"
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", user.lower())
    folder = ARCHIVE_DIR / safe
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def list_archived_stories() -> list[dict]:
    folder = _user_archive_dir()
    items = []
    for p in sorted(folder.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            items.append({
                "path": p,
                "title": data.get("story_title") or p.stem.replace("_", " ").title(),
                "updated": data.get("updated_at", "Saved"),
                "chars": len(data.get("characters", {})),
                "facts": len(data.get("established_facts", [])),
                "scenes": len(data.get("scene_history", [])),
                "data": data,
            })
        except Exception:
            continue
    return items


def render_plot_builder(memory: dict, persist_fn) -> None:
    st.header("📐 Six-Stage Dramatic Arc")
    st.caption("Structure your narrative spine and lock dramatic beats into your canon.")
    arc = memory.setdefault("plot_arc", {k: "" for k, _, _ in STAGES})
    lang = st.session_state.get("studio_language", "English")

    with st.expander("✨ AI Auto-Outline Six-Stage Arc", expanded=not any(arc.values())):
        c1, c2 = st.columns([3, 1])
        with c1:
            premise = st.text_input("Story Premise / Logline", placeholder="e.g., A Kolkata archivist uncovers a 1920s cipher...", key="arc_premise")
        with c2:
            arc_genre = st.selectbox("Arc Genre", ["Mystery", "Drama", "Thriller", "Fantasy", "Sci-Fi"], key="arc_genre")
        if st.button("🪄 Generate 6-Stage Outline", use_container_width=True):
            if not premise.strip():
                st.warning("Enter a story premise first.")
            else:
                with st.spinner("Architecting six-stage structure..."):
                    try:
                        memory["plot_arc"] = generate_plot_beats(premise, arc_genre, memory, language=lang)
                        persist_fn()
                        st.toast("📐 Six-Stage Dramatic Arc generated!")
                        st.rerun()
                    except Exception as err:
                        st.error(f"Plot generation failed: {err}")

    with st.form("six_stage_form"):
        updated_arc = {}
        for i in range(0, len(STAGES), 2):
            cols = st.columns(2)
            for j in range(2):
                key, label, hint = STAGES[i + j]
                with cols[j]:
                    updated_arc[key] = st.text_area(label, value=arc.get(key, ""), placeholder=hint, height=115, key=f"stage_{key}")
        if st.form_submit_button("💾 Save Dramatic Arc to Canon", type="primary", use_container_width=True):
            memory["plot_arc"] = updated_arc
            persist_fn()
            st.success("Six-Stage Dramatic Arc saved!")


def render_alternative_endings(memory: dict) -> None:
    st.header("🎭 Alternative Endings Studio")
    st.caption("Generate four divergent resolutions side by side—Happy, Sad, Unexpected Twist, and Open.")
    lang = st.session_state.get("studio_language", "English")
    premise = st.text_area("Current Screenplay or Story Summary", value=st.session_state.get("screenplay", ""), height=150, key="alt_endings_input")

    if st.button("⚡ Generate 4 Alternative Endings", type="primary"):
        if not premise.strip():
            st.warning("Provide a screenplay scene or story summary first.")
        else:
            with st.spinner("Synthesizing 4 parallel endings..."):
                try:
                    st.session_state.alt_endings = generate_alternative_endings(premise, memory, language=lang)
                    st.success("4 alternative endings synthesized!")
                except Exception as err:
                    st.error(f"Failed: {err}")

    endings = st.session_state.get("alt_endings")
    if endings:
        cols = st.columns(4)
        cards = [("happy", "🌟 Happy"), ("sad", "🌧️ Sad"), ("twist", "🌀 Unexpected Twist"), ("open", "🚪 Open Ending")]
        for col, (k, title) in zip(cols, cards):
            with col:
                raw_end = endings.get(k, "")
                audit = audit_lore(memory, raw_end, memory.get("characters", {}))
                score = audit.get("score", 100)
                issues = audit.get("issues", [])
                if not issues:
                    badge_html = f'<span style="color:#00F5D4;font-size:0.75rem;font-weight:700;">✅ CANON OK ({score}/100)</span>'
                else:
                    badge_html = f'<span style="color:#F43F5E;font-size:0.75rem;font-weight:700;">⚠️ {len(issues)} CONFLICT ({score}/100)</span>'
                body = html.escape(raw_end)
                st.markdown(
                    f'<div class="holo-panel"><strong>{title}</strong><br/>{badge_html}<br/><br/>{body}</div>',
                    unsafe_allow_html=True,
                )
                for iss in issues:
                    st.caption(f"⚠️ {iss.get('description', 'Canon conflict')}")
                if st.button(f"Use {title.split()[-1]}", key=f"use_end_{k}", use_container_width=True):
                    st.session_state.screenplay = (st.session_state.screenplay + "\n\n" + raw_end).strip()
                    st.toast(f"Appended {title} to Editor!")


def render_manuscript_archive(memory: dict, persist_fn) -> None:
    st.header("🗂️ Manuscript Archive (My Stories)")
    st.caption("Save snapshots of your story worlds and switch between multiple manuscripts anytime.")

    with st.form("save_archive_form"):
        c1, c2 = st.columns([3, 1])
        with c1:
            title = st.text_input("Manuscript / Universe Title", value=memory.get("story_title", "Untitled Manuscript"))
        with c2:
            st.write("")
            save_btn = st.form_submit_button("💾 Archive Story", type="primary", use_container_width=True)

    if save_btn:
        clean_title = title.strip() or "Untitled Manuscript"
        memory["story_title"] = clean_title
        memory["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        memory["saved_screenplay"] = st.session_state.get("screenplay", "")
        persist_fn()
        slug = re.sub(r"[^a-zA-Z0-9_-]", "_", clean_title.lower())[:48]
        (_user_archive_dir() / f"{slug}.json").write_text(json.dumps(memory, indent=2, ensure_ascii=False), encoding="utf-8")
        st.toast(f"Archived '{clean_title}'!")
        st.rerun()

    st.divider()
    stories = list_archived_stories()
    if not stories:
        st.info("No archived manuscripts yet. Save your current story world above.")
        return

    for idx, item in enumerate(stories):
        st.markdown(
            f'<div class="holo-panel"><strong>📘 {html.escape(item["title"])}</strong> · <em>{html.escape(item["updated"])}</em><br/>'
            f'Characters: <strong>{item["chars"]}</strong> | Facts: <strong>{item["facts"]}</strong> | Scenes: <strong>{item["scenes"]}</strong></div>',
            unsafe_allow_html=True,
        )
        b1, b2 = st.columns(2)
        with b1:
            if st.button("📂 Open Manuscript", key=f"load_ms_{idx}", use_container_width=True):
                loaded = item["data"]
                for k in ("characters", "established_facts", "world_rules", "scene_history"):
                    loaded.setdefault(k, {} if k == "characters" else [])
                st.session_state.memory = loaded
                st.session_state.screenplay = loaded.get("saved_screenplay", "")
                st.session_state.branches = []
                st.session_state.report = None
                persist_fn()
                st.toast(f"Loaded '{item['title']}'!")
                st.rerun()
        with b2:
            if st.button("🗑️ Delete", key=f"del_ms_{idx}", use_container_width=True):
                item["path"].unlink(missing_ok=True)
                st.toast("Manuscript deleted.")
                st.rerun()


def render_studio_settings(memory: dict, persist_fn) -> None:
    st.header("⚙️ Studio Settings")
    st.caption("Configure default writing language, generation length, and workspace preferences.")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🌐 Language & Localization")
        langs = ["English", "Hinglish (हिन्दी + English)", "Bengali (বাংলা)", "Hindi (हिन्दी)", "Spanish", "French"]
        cur_lang = st.session_state.get("studio_language", "English")
        st.session_state.studio_language = st.selectbox("Output Generation Language", langs, index=langs.index(cur_lang) if cur_lang in langs else 0)
    with col2:
        st.subheader("🎛️ Generation Defaults")
        lengths = ["Short (150-250 words)", "Medium (250-400 words)", "Long (450-700 words)"]
        cur_len = st.session_state.get("studio_length", "Medium (250-400 words)")
        st.session_state.studio_length = st.selectbox("Default Scene Length", lengths, index=lengths.index(cur_len) if cur_len in lengths else 1)

    st.divider()
    new_title = st.text_input("Active Story Title", value=memory.get("story_title", "Untitled Manuscript"))
    if st.button("Save Studio Preferences", type="primary"):
        memory["story_title"] = new_title.strip() or "Untitled Manuscript"
        persist_fn()
        st.success("Studio settings saved!")
