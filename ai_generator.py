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
    res = client.models.generate_content(
        model=_get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        contents=build_generation_prompt(request),
        config={"response_mime_type": "application/json"},
    )
    if not getattr(res, "text", None):
        raise GenerationError("Gemini returned empty response.")
    data = json.loads(res.text)
    if not isinstance(data, dict):
        raise GenerationError("Invalid JSON object.")
    return data

def build_generation_prompt(request: dict[str, Any]) -> str:
    mem = request.get("memory", {})
    chars = request.get("characters", mem.get("characters", {}))
    lore = request.get("lore", mem.get("world_rules", []))
    n = max(1, int(request.get("branch_count", 1)))
    return f"Create {n} {request.get('genre','Drama')} screenplay scene(s) for: {request.get('prompt','')}\nCharacters: {json.dumps(chars)}\nLore: {json.dumps(lore)}\nReturn ONLY JSON: {{\"branches\":[{{\"scene_id\":\"s1\",\"title\":\"Title\",\"screenplay_text\":\"Text\",\"assertions\":[],\"actions\":[],\"suggested_traits\":[]}}]}}"
