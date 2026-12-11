from __future__ import annotations
import json
import os
from typing import Any

class GenerationError(RuntimeError):
    pass

def generate_screenplay(request: dict[str, Any]) -> dict[str, Any]:
    api_key = _setting("DEEPSEEK_API_KEY")
    if not api_key:
        raise GenerationError("DEEPSEEK_API_KEY is not configured.")

    from openai import OpenAI

    client = OpenAI(
        api_key=api_key,
        base_url=_setting("DEEPSEEK_BASE_URL", "https://" + "https://deepseek.com"),
    )

    response = client.chat.completions.create(
        model=_setting("DEEPSEEK_MODEL", "deepseek-chat"),
        messages=[
            {"role": "system", "content": "You are a screenplay generator for LoreGuard. Return only valid JSON."},
            {"role": "user", "content": build_generation_prompt(request)},
        ],
        response_format={"type": "json_object"},
        temperature=0.7,
    )

    response_text = response.choices[0].message.content if response.choices else None
    if not response_text:
        raise GenerationError("DeepSeek returned an empty response.")

    result = json.loads(response_text)
    if not isinstance(result, dict):
        raise GenerationError("DeepSeek response must be a JSON object.")
    return result

def build_generation_prompt(request: dict[str, Any]) -> str:
    memory = request.get("memory", {})
    characters = request.get("characters", memory.get("characters", {}))
    lore = request.get("lore", memory.get("world_rules", []))
    branch_count = max(1, int(request.get("branch_count", 1)))

    return f"""
You are a screenplay generator for LoreGuard.
Create {branch_count} alternative screenplay scene(s) from this request:
{request.get('prompt', '')}

Genre: {request.get('genre', 'Drama')}
Established characters: {json.dumps(characters, ensure_ascii=False)}
Established lore and world rules: {json.dumps(lore, ensure_ascii=False)}

Respect every established character trait, fact, ability, and world rule.
Return only valid JSON with this exact shape:
{{
  "branches": [
    {{
      "scene_id": "generated_scene_1",
      "title": "Short scene title",
      "screenplay_text": "The screenplay scene text",
      "assertions": [{{"subject": "Name", "predicate": "occupation", "value": "value"}}],
      "actions": [{{"character": "Name", "action": "opens the door"}}],
      "suggested_traits": [{{"character": "Name", "trait": "trait"}}]
    }}
  ]
}}
Use canonical predicates: knows_language, occupation, and lives_in.
""".strip()

def _setting(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        secret_value = st.secrets.get(name)
    except Exception:
        secret_value = None
    return secret_value or default
