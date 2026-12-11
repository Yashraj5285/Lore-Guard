from __future__ import annotations

import os
import re
from typing import Literal
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# Canonical predicate vocabulary shared by all Person 2 components.
_PREDICATE_ALIASES = {
    "knows": "knows_language",
    "knows_language": "knows_language",
    "occupation_or_identity": "occupation",
    "occupation": "occupation",
    "lives_in": "lives_in",
}


# --- Pydantic Schemas for Structured LLM Output ---
class CandidateFact(BaseModel):
    subject: str = Field(description="Character name, capitalized (e.g., 'Mira').")
    predicate: Literal["occupation", "knows_language", "lives_in"] = Field(
        description="Canonical fact type."
    )
    value: str = Field(description="Extracted fact value (e.g., 'detective', 'French', 'Kolkata').")
    confidence: float = Field(description="Confidence score between 0.0 and 1.0.")
    status: Literal["candidate"] = "candidate"
    source_text: str = Field(description="Exact sentence or clause from the screenplay.")


class CandidateAction(BaseModel):
    character: str = Field(description="Character performing the action.")
    action: str = Field(description="Action verb and object in lowercase (e.g., 'enters the archive').")
    confidence: float = Field(description="Confidence score between 0.0 and 1.0.")
    status: Literal["candidate"] = "candidate"
    source_text: str = Field(description="Exact sentence or clause from the screenplay.")


class ExtractionResult(BaseModel):
    candidate_facts: list[CandidateFact]
    candidate_actions: list[CandidateAction]
    ignored_sentences: list[str]
    requires_human_review: bool = True


def normalize_predicate(predicate: str) -> str:
    """Return the canonical predicate name for a supported fact."""
    normalized = " ".join(str(predicate).strip().lower().split())
    return _PREDICATE_ALIASES.get(normalized, normalized)


def normalize_value(value) -> str:
    """Normalize text values for case- and whitespace-insensitive comparison."""
    return " ".join(str(value).strip().lower().split())


def extract_candidates(screenplay_text: str, use_llm: bool = True) -> dict:
    """
    Extract candidate facts/actions from screenplay prose using Gemini Structured Outputs,
    with automatic fallback to conservative regex rules if no API key is configured.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not use_llm or not api_key:
        return _extract_candidates_regex(screenplay_text)

    client = genai.Client(api_key=api_key)

    prompt = f"""
    Analyze the following screenplay excerpt and extract canonical character facts and physical actions.
    - Only extract explicit or strongly implied facts matching the allowed predicates: 'occupation', 'knows_language', 'lives_in'.
    - Extract concrete character actions (e.g., entering rooms, opening doors, taking items).
    - Place any dialogue, scene headings, or sentences without extractable facts/actions into 'ignored_sentences'.

    Screenplay text:
    {screenplay_text}
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ExtractionResult,
                temperature=0.1,
            ),
        )
        parsed = ExtractionResult.model_validate_json(response.text)
        result = parsed.model_dump()
        # Ensure predicates are strictly normalized
        for fact in result["candidate_facts"]:
            fact["predicate"] = normalize_predicate(fact["predicate"])
        return result
    except Exception as e:
        print(f"[Lore-Guard Warning] LLM extraction failed ({e}), falling back to regex.")
        return _extract_candidates_regex(screenplay_text)


def _extract_candidates_regex(screenplay_text: str) -> dict:
    """Original conservative rule-based fallback extractor."""
    facts = []
    actions = []
    ignored_sentences = []

    sentences = [
        part.strip()
        for part in re.split(r"(?<=[.!?])\s+|\n+", screenplay_text)
        if part.strip()
    ]

    fact_patterns = [
        (re.compile(r"^(?P<name>[A-Z][a-z]+)\s+is\s+(?:a|an)\s+(?P<value>[^.!?]+)[.!?]?$"), "occupation"),
        (re.compile(r"^(?P<name>[A-Z][a-z]+)\s+knows\s+(?P<value>[^.!?]+)[.!?]?$"), "knows_language"),
        (re.compile(r"^(?P<name>[A-Z][a-z]+)\s+lives\s+in\s+(?P<value>[^.!?]+)[.!?]?$"), "lives_in"),
    ]

    action_pattern = re.compile(
        r"^(?P<name>[A-Z][a-z]+)\s+"
        r"(?P<action>enters|leaves|opens|closes|takes|finds|checks|"
        r"reads|writes|runs|walks|speaks|looks at|picks up)\s+"
        r"(?P<object>[^.!?]+)[.!?]?$",
        re.IGNORECASE
    )

    for sentence in sentences:
        matched = False
        for pattern, predicate in fact_patterns:
            match = pattern.match(sentence)
            if match:
                facts.append({
                    "subject": match.group("name"),
                    "predicate": predicate,
                    "value": match.group("value").strip(),
                    "confidence": 0.85,
                    "status": "candidate",
                    "source_text": sentence
                })
                matched = True
                break

        if matched:
            continue

        match = action_pattern.match(sentence)
        if match:
            actions.append({
                "character": match.group("name"),
                "action": f'{match.group("action").lower()} {match.group("object").strip()}',
                "confidence": 0.85,
                "status": "candidate",
                "source_text": sentence
            })
            matched = True

        if not matched:
            ignored_sentences.append(sentence)

    return {
        "candidate_facts": facts,
        "candidate_actions": actions,
        "ignored_sentences": ignored_sentences,
        "requires_human_review": True
    }


def approve_candidate_fact(candidate: dict, fact_id: str) -> dict:
    """Convert a reviewed candidate into the established-fact schema."""
    required = ("subject", "predicate", "value")
    missing = [key for key in required if key not in candidate]
    if missing:
        raise ValueError(f"Candidate missing fields: {', '.join(missing)}")
    return {
        "id": fact_id,
        "subject": candidate["subject"],
        "predicate": normalize_predicate(candidate["predicate"]),
        "value": candidate["value"],
        "severity": "high",
        "source_text": candidate.get("source_text", ""),
        "reviewed": True
    }

