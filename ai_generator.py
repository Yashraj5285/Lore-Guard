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
    n = max(1, int(request.get("branch_count", 1)))
    return f"Create {n} {request.get('genre','Drama')} screenplay scene(s) for: {request.get('prompt','')}\nCharacters: {json.dumps(chars)}\nLore: {json.dumps(lore)}\nReturn ONLY JSON: {{\"branches\":[{{\"scene_id\":\"s1\",\"title\":\"Title\",\"screenplay_text\":\"Text\",\"assertions\":[],\"actions\":[],\"suggested_traits\":[]}}]}}"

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
