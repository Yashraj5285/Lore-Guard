from __future__ import annotations
import json
from export_utils import to_fountain, to_screenplay_pdf
from studio_modules import STAGES, list_archived_stories
from ai_generator import build_generation_prompt


def test_fountain_export_format():
    script = "INT. ARCHIVE VAULT - NIGHT\n\nMIRA examines the 1920s cipher."
    out = to_fountain(script, title="Kolkata Noir")
    assert "Title: KOLKATA NOIR" in out
    assert "===" in out
    assert "MIRA examines the 1920s cipher." in out


def test_pdf_export_valid_header_and_eof():
    script = "INT. HOWRAH STATION - DAWN\n\nARJUN waits by Platform 9."
    pdf_bytes = to_screenplay_pdf(script, title="Howrah Dawn")
    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-1.4")
    assert pdf_bytes.rstrip().endswith(b"%%EOF")


def test_six_stage_arc_structure():
    keys = [stage[0] for stage in STAGES]
    assert keys == [
        "introduction",
        "inciting_incident",
        "rising_action",
        "climax",
        "falling_action",
        "resolution",
    ]


def test_multilingual_and_plot_arc_prompt_injection():
    req = {
        "prompt": "Mira opens the vault.",
        "genre": "Mystery",
        "language": "Bengali (বাংলা)",
        "scene_length": "Short (150-250 words)",
        "memory": {
            "characters": {"Mira": {"traits": ["calm"]}},
            "world_rules": [{"id": "R-001", "description": "Dual keys required."}],
            "plot_arc": {"climax": "Midnight confrontation in the vault."},
        },
        "branch_count": 2,
    }
    prompt = build_generation_prompt(req)
    assert "Bengali" in prompt
    assert "Midnight confrontation in the vault." in prompt
    assert "Short (150-250 words)" in prompt


def test_list_archived_stories_reads_json(tmp_path, monkeypatch):
    import studio_modules

    monkeypatch.setattr(studio_modules, "ARCHIVE_DIR", tmp_path)
    guest_dir = tmp_path / "guest"
    guest_dir.mkdir(parents=True, exist_ok=True)
    sample = {
        "story_title": "Test Mystery",
        "updated_at": "2026-12-12 01:00",
        "characters": {"Mira": {}},
        "established_facts": [{"id": "F-001"}],
        "scene_history": [],
    }
    (guest_dir / "test_mystery.json").write_text(json.dumps(sample), encoding="utf-8")

    items = list_archived_stories()
    assert len(items) == 1
    assert items[0]["title"] == "Test Mystery"
    assert items[0]["chars"] == 1
    assert items[0]["facts"] == 1

def test_transcribe_voice_prompt_mocked(monkeypatch):
    import ai_generator

    class DummyModels:
        def generate_content(self, model, contents):
            assert len(contents) == 2
            assert "Bengali" in contents[0]
            return type("Resp", (), {"text": "  Mira enters the dark archive vault.  "})()

    class DummyClient:
        models = DummyModels()

    monkeypatch.setattr(ai_generator, "_get_secret", lambda name, default=None: "fake-key" if name == "GEMINI_API_KEY" else default)
    monkeypatch.setattr(ai_generator, "_get_client", lambda key: DummyClient())

    result = ai_generator.transcribe_voice_prompt(b"RIFFfakewav", mime_type="audio/wav", language="Bengali (বাংলা)")
    assert result == "Mira enters the dark archive vault."

def test_dictate_screenplay_lines_mocked(monkeypatch):
    import ai_generator

    class DummyModels:
        def generate_content(self, model, contents):
            assert "Mira" in contents[0]
            return type("Resp", (), {"text": "INT. ARCHIVE VAULT - NIGHT\n\nMIRA\nWhere is the cipher?"})()

    class DummyClient:
        models = DummyModels()

    monkeypatch.setattr(ai_generator, "_get_secret", lambda name, default=None: "fake-key" if name == "GEMINI_API_KEY" else default)
    monkeypatch.setattr(ai_generator, "_get_client", lambda key: DummyClient())

    mem = {"characters": {"Mira": {"traits": ["observant"]}}}
    result = ai_generator.dictate_screenplay_lines(b"RIFFfakewav", memory=mem, language="English")
    assert "INT. ARCHIVE VAULT - NIGHT" in result
    assert "MIRA" in result
