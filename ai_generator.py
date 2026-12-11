from __future__ import annotations
import json, os
from typing import Any

class GenerationError(RuntimeError):
    pass

def _get_secret(name: str, default: str | None = None) -> str | None:
    try:
        import streamlit as st
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass
    return os.getenv(name) or default

def _get_client(api_key: str):
    try:
        import streamlit as st
        @st.cache_resource(show_spinner=False)
        def _cached(k: str):
            from google import genai
            return genai.Client(api_key=k)
        return _cached(api_key)
    except Exception:
        from google import genai
        return genai.Client(api_key=api_key)

def generate_screenplay(request: dict[str, Any]) -> dict[str, Any]:
    api_key = _get_secret("GEMINI_API_KEY")
    if not api_key:
        raise GenerationError("GEMINI_API_KEY missing in st.secrets.")
    client = _get_client(api_key)
    import time
    models = [_get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite"), "gemini-3.1-flash-lite", "gemini-3-flash-preview"]
    res, last_err = None, None
    for m in dict.fromkeys(models):
        for attempt in range(2):
            try:
                res = client.models.generate_content(
                    model=m,
                    contents=build_generation_prompt(request),
                    config={"response_mime_type": "application/json"},
                )
                break
            except Exception as e:
                last_err = e
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(1.5)
                    continue
                raise
        if res is not None:
            break
    if res is None:
        raise GenerationError(f"All Gemini models temporarily busy: {last_err}")
    if not getattr(res, "text", None):
        raise GenerationError("Gemini returned empty response.")
    data = json.loads(res.text)
    if not isinstance(data, dict):
        raise GenerationError("Invalid JSON object.")
    for b in data.get("branches", []) if isinstance(data.get("branches"), list) else []:
        if isinstance(b, dict):
            for k in ("assertions", "actions", "suggested_traits"):
                b[k] = [x for x in (b.get(k) or []) if isinstance(x, dict)]
    return data

def build_generation_prompt(request: dict[str, Any]) -> str:
    mem = request.get("memory", {})
    chars = request.get("characters", mem.get("characters", {}))
    lore = request.get("lore", mem.get("world_rules", []))
    plot_arc = mem.get("plot_arc", {})
    lang = request.get("language", "English")
    length_guide = request.get("scene_length", "Medium (250-400 words)")
    n = max(1, int(request.get("branch_count", 1)))
    lang_rule = (
        f"4. Write the screenplay dialogue and action lines in {lang} (keep standard INT./EXT. headers clear).\n"
        if lang and lang != "English" else ""
    )
    arc_block = (
        f"Six-Stage Plot Arc: {json.dumps(plot_arc, ensure_ascii=False)}\n"
        if isinstance(plot_arc, dict) and any(plot_arc.values()) else ""
    )
    return (
        f"You are an award-winning screenwriter for LoreGuard. Write {n} DISTINCT, vivid {request.get('genre','Drama')} screenplay scene(s) for:\n"
        f"Prompt: {request.get('prompt','')}\n"
        f"Target Length: {length_guide}\n\n"
        f"Characters: {json.dumps(chars, ensure_ascii=False)}\n"
        f"World Rules & Lore: {json.dumps(lore, ensure_ascii=False)}\n"
        f"{arc_block}\n"
        "CRITICAL WRITING RULES:\n"
        "1. Make every branch feel completely different in pacing, mood, and plot direction:\n"
        "   - Branch 1: Slow-burn suspense, atmospheric sensory details, rising dread and anticipation.\n"
        "   - Branch 2: Sharp dialogue full of subtext, hidden motives, and an unexpected reveal.\n"
        "   - Branch 3: High-stakes urgency, ticking-clock tension, ending on a gripping cliffhanger.\n"
        "2. Use proper screenplay format (INT./EXT. sluglines, visual action lines, sharp dialogue—never summarize).\n"
        "3. Strictly obey all character traits, facts, and world rules.\n"
        f"{lang_rule}"
        'Return ONLY valid JSON: {"branches":[{"scene_id":"s1","title":"Evocative Title","screenplay_text":"Full formatted screenplay scene","assertions":[{"subject":"Mira","predicate":"lives_in","value":"Kolkata"}],"actions":[{"character":"Mira","action":"opens door"}],"suggested_traits":[{"character":"Mira","trait":"calm"}]}]}'
    )

def repair_screenplay(screenplay_text: str, issues: list[dict[str, Any]], memory: dict[str, Any]) -> str:
    """Rewrite only the conflicting lines in screenplay_text while preserving the rest."""
    api_key = _get_secret("GEMINI_API_KEY")
    if not api_key:
        raise GenerationError("GEMINI_API_KEY missing in st.secrets.")
    client = _get_client(api_key)
    prompt = (
        "Fix ONLY the continuity contradictions listed below in this screenplay. "
        "Keep all other dialogue, tone, and action intact. Return ONLY the corrected screenplay text.\n\n"
        f"Contradictions to fix:\n{json.dumps(issues, ensure_ascii=False)}\n\n"
        f"Established Canon Facts:\n{json.dumps(memory.get('established_facts', []), ensure_ascii=False)}\n\n"
        f"Screenplay:\n{screenplay_text}"
    )
    import time
    models = [_get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite"), "gemini-3.1-flash-lite", "gemini-3-flash-preview"]
    for m in dict.fromkeys(models):
        for _ in range(2):
            try:
                res = client.models.generate_content(model=m, contents=prompt)
                if getattr(res, "text", None):
                    return res.text.strip()
            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(1.5)
                    continue
                raise
    raise GenerationError("Could not auto-fix screenplay right now; please retry.")


def generate_alternative_endings(premise: str, memory: dict[str, Any], language: str = "English") -> dict[str, str]:
    """Generate 4 distinct endings: Happy, Sad, Unexpected Twist, and Open."""
    api_key = _get_secret("GEMINI_API_KEY")
    if not api_key:
        raise GenerationError("GEMINI_API_KEY missing in st.secrets.")
    client = _get_client(api_key)
    lang_note = f"Write all 4 endings in {language}." if language != "English" else "Write in English."
    prompt = (
        f"Based on this story/screenplay context, write 4 vivid, distinct endings. {lang_note}\n\n"
        f"Story / Premise:\n{premise}\n\n"
        f"Characters & Lore:\n{json.dumps({'characters': memory.get('characters', {}), 'rules': memory.get('world_rules', [])}, ensure_ascii=False)}\n\n"
        'Return ONLY valid JSON with exact keys: {"happy":"...","sad":"...","twist":"...","open":"..."}'
    )
    import time
    models = [_get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite"), "gemini-3.1-flash-lite", "gemini-3-flash-preview"]
    for m in dict.fromkeys(models):
        for _ in range(2):
            try:
                res = client.models.generate_content(
                    model=m,
                    contents=prompt,
                    config={"response_mime_type": "application/json"},
                )
                if getattr(res, "text", None):
                    data = json.loads(res.text)
                    if isinstance(data, dict):
                        return {k: str(data.get(k, "")) for k in ("happy", "sad", "twist", "open")}
            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(1.5)
                    continue
                raise
    raise GenerationError("Could not generate alternative endings right now; please retry.")


def generate_plot_beats(premise: str, genre: str, memory: dict[str, Any], language: str = "English") -> dict[str, str]:
    """Auto-fill a Six-Stage Dramatic Arc from a story premise."""
    api_key = _get_secret("GEMINI_API_KEY")
    if not api_key:
        raise GenerationError("GEMINI_API_KEY missing in st.secrets.")
    client = _get_client(api_key)
    lang_note = f"Write all stage descriptions in {language}." if language != "English" else "Write in English."
    prompt = (
        f"Create a compelling Six-Stage Dramatic Arc for a {genre} story. {lang_note}\n"
        f"Premise: {premise}\n"
        f"Existing Characters: {json.dumps(list((memory.get('characters') or {}).keys()), ensure_ascii=False)}\n\n"
        'Return ONLY valid JSON with exact keys: {"introduction":"...","inciting_incident":"...","rising_action":"...","climax":"...","falling_action":"...","resolution":"..."}'
    )
    import time
    models = [_get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite"), "gemini-3.1-flash-lite", "gemini-3-flash-preview"]
    for m in dict.fromkeys(models):
        for _ in range(2):
            try:
                res = client.models.generate_content(
                    model=m,
                    contents=prompt,
                    config={"response_mime_type": "application/json"},
                )
                if getattr(res, "text", None):
                    data = json.loads(res.text)
                    if isinstance(data, dict):
                        keys = ("introduction", "inciting_incident", "rising_action", "climax", "falling_action", "resolution")
                        return {k: str(data.get(k, "")) for k in keys}
            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(1.5)
                    continue
                raise
    raise GenerationError("Could not generate plot arc right now; please retry.")


def generate_character_profile(concept: str, memory: dict[str, Any], language: str = "English") -> dict[str, Any]:
    """Generate a complete canon-ready character profile from a 1-line concept."""
    api_key = _get_secret("GEMINI_API_KEY")
    if not api_key:
        raise GenerationError("GEMINI_API_KEY missing in st.secrets.")
    client = _get_client(api_key)
    lang_note = f"Write the description in {language}." if language != "English" else "Write in English."
    existing = list((memory.get("characters") or {}).keys())
    prompt = (
        f"Create a rich screenplay character profile based on this concept: {concept}\n"
        f"{lang_note}\n"
        f"Avoid duplicating existing character names: {json.dumps(existing, ensure_ascii=False)}\n"
        f"World Rules: {json.dumps(memory.get('world_rules', []), ensure_ascii=False)}\n\n"
        'Return ONLY valid JSON with exact keys: '
        '{"name":"FirstName","description":"2-sentence vivid bio","traits":["trait1","trait2","trait3"],'
        '"contradictory_traits":{"opposite_trait":["trait1"]},"known_facts":{"occupation":"...","lives_in":"...","knows_language":"..."}}'
    )
    import time
    models = [_get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite"), "gemini-3.1-flash-lite", "gemini-3-flash-preview"]
    for m in dict.fromkeys(models):
        for _ in range(2):
            try:
                res = client.models.generate_content(
                    model=m,
                    contents=prompt,
                    config={"response_mime_type": "application/json"},
                )
                if getattr(res, "text", None):
                    data = json.loads(res.text)
                    if isinstance(data, dict) and data.get("name"):
                        return {
                            "name": str(data["name"]).strip(),
                            "description": str(data.get("description", "")),
                            "traits": [str(t).strip() for t in (data.get("traits") or []) if str(t).strip()],
                            "contradictory_traits": data.get("contradictory_traits") if isinstance(data.get("contradictory_traits"), dict) else {},
                            "known_facts": data.get("known_facts") if isinstance(data.get("known_facts"), dict) else {},
                        }
            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(1.5)
                    continue
                raise
    raise GenerationError("Could not generate character profile right now; please retry.")


def transcribe_voice_prompt(audio_bytes: bytes, mime_type: str = "audio/wav", language: str = "English") -> str:
    """Transcribe spoken scene ideas using Gemini multimodal audio input."""
    api_key = _get_secret("GEMINI_API_KEY")
    if not api_key:
        raise GenerationError("GEMINI_API_KEY missing in st.secrets.")
    client = _get_client(api_key)
    from google.genai import types
    lang_hint = f"The speaker may speak in {language} or English. Transcribe accurately in the spoken language."
    prompt = (
        f"Transcribe this voice recording cleanly into a clear screenplay scene directive or dialogue. "
        f"{lang_hint} Return ONLY the transcribed text with no commentary."
    )
    import time
    models = [_get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite"), "gemini-3.1-flash-lite", "gemini-3-flash-preview"]
    audio_part = types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)
    for m in dict.fromkeys(models):
        for _ in range(2):
            try:
                res = client.models.generate_content(
                    model=m,
                    contents=[prompt, audio_part],
                )
                if getattr(res, "text", None):
                    return res.text.strip()
            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(1.5)
                    continue
                raise
    raise GenerationError("Could not transcribe voice note right now; please retry.")


def dictate_screenplay_lines(audio_bytes: bytes, mime_type: str = "audio/wav", memory: dict[str, Any] | None = None, language: str = "English") -> str:
    """Convert spoken voice notes directly into properly formatted screenplay lines."""
    api_key = _get_secret("GEMINI_API_KEY")
    if not api_key:
        raise GenerationError("GEMINI_API_KEY missing in st.secrets.")
    client = _get_client(api_key)
    from google.genai import types
    chars = list(((memory or {}).get("characters") or {}).keys())
    lang_hint = f"Write dialogue and action lines in {language} (keep standard INT./EXT. headers clear)." if language != "English" else "Write in English."
    prompt = (
        "Listen to this voice recording from a screenwriter and convert what they say directly into "
        "properly formatted screenplay text (using INT./EXT. scene headings, uppercase CHARACTER cues, dialogue, and crisp present-tense action lines). "
        f"Known characters in this universe: {json.dumps(chars, ensure_ascii=False)}. "
        f"{lang_hint} Return ONLY the formatted screenplay lines with no markdown fences or commentary."
    )
    import time
    models = [_get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite"), "gemini-3.1-flash-lite", "gemini-3-flash-preview"]
    audio_part = types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)
    for m in dict.fromkeys(models):
        for _ in range(2):
            try:
                res = client.models.generate_content(
                    model=m,
                    contents=[prompt, audio_part],
                )
                if getattr(res, "text", None):
                    return res.text.strip()
            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(1.5)
                    continue
                raise
    raise GenerationError("Could not convert voice dictation right now; please retry.")


def extract_script_from_image(image_bytes: bytes, mime_type: str = "image/jpeg", language: str = "English") -> str:
    """Read handwritten notes or printed script pages from a camera photo into formatted screenplay text."""
    api_key = _get_secret("GEMINI_API_KEY")
    if not api_key:
        raise GenerationError("GEMINI_API_KEY missing in st.secrets.")
    client = _get_client(api_key)
    from google.genai import types
    lang_hint = f"Output dialogue and action lines in {language} (keep standard INT./EXT. headers clear)." if language != "English" else "Output in English."
    prompt = (
        "Read the handwritten notes, storyboard text, or script page in this photo and convert it into "
        "clean, properly formatted screenplay text (INT./EXT. sluglines, CHARACTER cues, dialogue, and action lines). "
        f"{lang_hint} Return ONLY the formatted screenplay text with no markdown fences."
    )
    import time
    models = [_get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite"), "gemini-3.1-flash-lite", "gemini-3-flash-preview"]
    img_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
    for m in dict.fromkeys(models):
        for _ in range(2):
            try:
                res = client.models.generate_content(
                    model=m,
                    contents=[prompt, img_part],
                )
                if getattr(res, "text", None):
                    return res.text.strip()
            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(1.5)
                    continue
                raise
    raise GenerationError("Could not read script from photo right now; please retry.")


def suggest_midscene_twists(screenplay_text: str, memory: dict[str, Any], language: str = "English") -> list[dict[str, str]]:
    """Generate 3 canon-safe mid-scene plot twists that can be injected directly into an ongoing script."""
    api_key = _get_secret("GEMINI_API_KEY")
    if not api_key:
        raise GenerationError("GEMINI_API_KEY missing in st.secrets.")
    client = _get_client(api_key)
    lang_note = f"Write the twist titles, hooks, and screenplay beats in {language}." if language != "English" else "Write in English."
    prompt = (
        "You are a master screenplay script doctor. Read the current screenplay draft and established canon, "
        "then propose 3 unexpected, high-tension MID-SCENE plot twists that escalate the scene without violating established facts or world rules. "
        f"{lang_note}\n\n"
        f"Current Screenplay:\n{screenplay_text}\n\n"
        f"Characters & Canon Rules:\n{json.dumps({'characters': memory.get('characters', {}), 'facts': memory.get('established_facts', []), 'rules': memory.get('world_rules', [])}, ensure_ascii=False)}\n\n"
        'Return ONLY valid JSON: {"twists":[{"type":"Subtle Betrayal","hook":"1-line summary","screenplay_beat":"Formatted screenplay action & dialogue lines to insert right now"}]}'
    )
    import time
    models = [_get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite"), "gemini-3.1-flash-lite", "gemini-3-flash-preview"]
    for m in dict.fromkeys(models):
        for _ in range(2):
            try:
                res = client.models.generate_content(
                    model=m,
                    contents=prompt,
                    config={"response_mime_type": "application/json"},
                )
                if getattr(res, "text", None):
                    data = json.loads(res.text)
                    twists = data.get("twists") if isinstance(data, dict) else None
                    if isinstance(twists, list):
                        return [
                            {
                                "type": str(t.get("type", "Plot Twist")),
                                "hook": str(t.get("hook", "")),
                                "screenplay_beat": str(t.get("screenplay_beat", "")),
                            }
                            for t in twists[:3]
                            if isinstance(t, dict)
                        ]
            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(1.5)
                    continue
                raise
    raise GenerationError("Could not generate mid-scene twists right now; please retry.")
