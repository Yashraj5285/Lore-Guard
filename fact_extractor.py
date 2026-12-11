from __future__ import annotations
import os
import re
from typing import Literal
from pydantic import BaseModel, Field

_PREDICATE_ALIASES = {
    "knows": "knows_language",
    "knows_language": "knows_language",
    "occupation_or_identity": "occupation",
    "occupation": "occupation",
    "lives_in": "lives_in",
}

class CandidateFact(BaseModel):
    subject: str
    predicate: Literal["occupation", "knows_language", "lives_in"]
    value: str
    confidence: float
    status: Literal["candidate"] = "candidate"
    source_text: str

class CandidateAction(BaseModel):
    character: str
    action: str
    confidence: float
    status: Literal["candidate"] = "candidate"
    source_text: str

class ExtractionResult(BaseModel):
    candidate_facts: list[CandidateFact]
    candidate_actions: list[CandidateAction]
    ignored_sentences: list[str]
    requires_human_review: bool = True

def normalize_predicate(predicate: str) -> str:
    normalized = " ".join(str(predicate).strip().lower().split())
    return _PREDICATE_ALIASES.get(normalized, normalized)

def normalize_value(value) -> str:
    return " ".join(str(value).strip().lower().split())

def _get_deepseek_key() -> str | None:
    key = os.environ.get("DEEPSEEK_API_KEY")
    if key:
        return key
    try:
        import streamlit as st
        return st.secrets.get("DEEPSEEK_API_KEY")
    except Exception:
        return None

def extract_candidates(screenplay_text: str, use_llm: bool = True) -> dict:
    api_key = _get_deepseek_key()
    if not use_llm or not api_key:
        return _extract_candidates_regex(screenplay_text)

    try:
        from openai import OpenAI
        client = OpenAI(
            api_key=api_key,
            base_url=os.environ.get("DEEPSEEK_BASE_URL", "https://" + "https://deepseek.com"),
        )
        prompt = f"""
Extract canonical character facts ('occupation', 'knows_language', 'lives_in') and physical actions from this screenplay.
Return valid JSON matching:
{{"candidate_facts": [{{"subject": "Mira", "predicate": "occupation", "value": "detective", "confidence": 0.95, "status": "candidate", "source_text": "..."}}], "candidate_actions": [], "ignored_sentences": [], "requires_human_review": true}}

Screenplay:
{screenplay_text}
"""
        response = client.chat.completions.create(
            model=os.environ.get("DEEPSEEK_MODEL", "deepseek-chat"),
            messages=[
                {"role": "system", "content": "Extract structured screenplay facts as valid JSON only."},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.1,
        )
        parsed = ExtractionResult.model_validate_json(response.choices[0].message.content or "{}")
        result = parsed.model_dump()
        for fact in result["candidate_facts"]:
            fact["predicate"] = normalize_predicate(fact["predicate"])
        return result
    except Exception:
        return _extract_candidates_regex(screenplay_text)

def _extract_candidates_regex(screenplay_text: str) -> dict:
    facts, actions, ignored_sentences = [], [], []
    sentences = [p.strip() for p in re.split(r"(?<=[.!?])\s+|\n+", screenplay_text) if p.strip()]
    fact_patterns = [
        (re.compile(r"^(?P<name>[A-Z][a-z]+)\s+is\s+(?:a|an)\s+(?P<value>[^.!?]+)[.!?]?$"), "occupation"),
        (re.compile(r"^(?P<name>[A-Z][a-z]+)\s+knows\s+(?P<value>[^.!?]+)[.!?]?$"), "knows_language"),
        (re.compile(r"^(?P<name>[A-Z][a-z]+)\s+lives\s+in\s+(?P<value>[^.!?]+)[.!?]?$"), "lives_in"),
    ]
    action_pattern = re.compile(
        r"^(?P<name>[A-Z][a-z]+)\s+(?P<action>enters|leaves|opens|closes|takes|finds|checks|reads|writes|runs|walks|speaks|looks at|picks up)\s+(?P<object>[^.!?]+)[.!?]?$",
        re.IGNORECASE,
    )
    for sentence in sentences:
        matched = False
        for pattern, predicate in fact_patterns:
            match = pattern.match(sentence)
            if match:
                facts.append({"subject": match.group("name"), "predicate": predicate, "value": match.group("value").strip(), "confidence": 0.85, "status": "candidate", "source_text": sentence})
                matched = True
                break
        if matched:
            continue
        match = action_pattern.match(sentence)
        if match:
            actions.append({"character": match.group("name"), "action": f'{match.group("action").lower()} {match.group("object").strip()}', "confidence": 0.85, "status": "candidate", "source_text": sentence})
            matched = True
        if not matched:
            ignored_sentences.append(sentence)
    return {"candidate_facts": facts, "candidate_actions": actions, "ignored_sentences": ignored_sentences, "requires_human_review": True}

def approve_candidate_fact(candidate: dict, fact_id: str) -> dict:
    required = ("subject", "predicate", "value")
    missing = [k for k in required if k not in candidate]
    if missing:
        raise ValueError(f"Candidate missing fields: {', '.join(missing)}")
    return {"id": fact_id, "subject": candidate["subject"], "predicate": normalize_predicate(candidate["predicate"]), "value": candidate["value"], "severity": "high", "source_text": candidate.get("source_text", ""), "reviewed": True}
