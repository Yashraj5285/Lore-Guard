import streamlit as st
import streamlit.components.v1 as components
import json
import html
import re
from pathlib import Path

import copy
from consistency_engine import DEFAULT_MEMORY, load_memory, remember_scene, save_memory
from lore_guard import audit_lore
from fact_extractor import approve_candidate_fact, extract_candidates
from ai_generator import generate_screenplay, repair_screenplay, generate_character_profile, transcribe_voice_prompt, dictate_screenplay_lines, extract_script_from_image, suggest_midscene_twists
from integration import generate_and_check
from export_utils import to_fountain, to_screenplay_pdf
from studio_modules import render_plot_builder, render_alternative_endings, render_manuscript_archive, render_studio_settings, list_archived_stories


# ==========================================
# 1. CONFIGURATION & FUTURISTIC THEME CSS
# ==========================================

st.set_page_config(
    page_title="LOREGUARD // AI CANON CORE",
    page_icon=str(Path(__file__).parent / "assets" / "app_icon.png"),
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
/* Deep-Space Cyber Grid Background */
.stApp {
    background-color: #050811;
    background-image:
        radial-gradient(circle at 12% 10%, rgba(0, 245, 212, 0.09), transparent 35%),
        radial-gradient(circle at 88% 18%, rgba(168, 85, 247, 0.12), transparent 40%),
        linear-gradient(rgba(0, 245, 212, 0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0, 245, 212, 0.03) 1px, transparent 1px);
    background-size: 100% 100%, 100% 100%, 40px 40px, 40px 40px;
    color: #E2E8F0;
}

/* Sidebar Glass Styling */
section[data-testid="stSidebar"] {
    background: rgba(8, 13, 26, 0.92);
    border-right: 1px solid rgba(0, 245, 212, 0.25);
}

/* Futuristic HUD Headings */
h1, h2, h3, .hud-title {
    font-family: 'Segoe UI', 'Roboto', 'Helvetica Neue', sans-serif !important;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.hud-hero {
    background: linear-gradient(135deg, rgba(11, 17, 32, 0.85), rgba(22, 16, 48, 0.75));
    border: 1px solid rgba(0, 245, 212, 0.35);
    border-left: 5px solid #00F5D4;
    border-radius: 12px;
    padding: 1.4rem 1.8rem;
    box-shadow: 0 0 30px rgba(0, 245, 212, 0.1);
    margin-bottom: 1.2rem;
}

.hud-title {
    font-size: 2.3rem;
    font-weight: 800;
    background: linear-gradient(90deg, #00F5D4 0%, #38BDF8 50%, #A855F7 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}

.hud-subtitle {
    font-family: 'Courier New', Courier, monospace;
    color: #94A3B8;
    font-size: 0.95rem;
    margin-top: 0.35rem;
}

.hud-status-pill {
    display: inline-block;
    margin-top: 0.7rem;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    background: rgba(0, 245, 212, 0.12);
    border: 1px solid rgba(0, 245, 212, 0.5);
    color: #00F5D4;
    font-family: 'Courier New', Courier, monospace;
    font-size: 0.78rem;
    letter-spacing: 1px;
}

/* Holographic Frosted-Glass Panels */
.holo-panel {
    background: rgba(11, 17, 32, 0.75);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(0, 245, 212, 0.3);
    box-shadow: 0 0 20px rgba(0, 245, 212, 0.08), inset 0 0 12px rgba(0, 245, 212, 0.04);
    border-radius: 10px;
    padding: 1.1rem 1.4rem;
    font-family: 'Courier New', Courier, monospace;
    color: #E2E8F0;
    line-height: 1.65;
    margin-bottom: 0.85rem;
    white-space: pre-wrap;
}

/* Neon Conflict & Verified Alerts */
.hud-alert-conflict {
    background: rgba(244, 63, 94, 0.12);
    border: 1px solid rgba(244, 63, 94, 0.45);
    border-left: 4px solid #F43F5E;
    box-shadow: 0 0 16px rgba(244, 63, 94, 0.2);
    color: #FDA4AF;
    font-family: 'Courier New', Courier, monospace;
    padding: 0.75rem 1rem;
    border-radius: 8px;
    margin-bottom: 0.6rem;
}

.hud-alert-ok {
    background: rgba(0, 245, 212, 0.09);
    border: 1px solid rgba(0, 245, 212, 0.4);
    border-left: 4px solid #00F5D4;
    box-shadow: 0 0 16px rgba(0, 245, 212, 0.15);
    color: #99F6E4;
    font-family: 'Courier New', Courier, monospace;
    padding: 0.75rem 1rem;
    border-radius: 8px;
    margin-bottom: 0.6rem;
}

/* Animated Cyber Buttons with Laser-Sweep Hover */
div.stButton > button,
div.stDownloadButton > button,
div[data-testid="stFormSubmitButton"] > button {
    position: relative;
    overflow: hidden;
    background: linear-gradient(90deg, rgba(0, 245, 212, 0.12), rgba(168, 85, 247, 0.18));
    color: #00F5D4;
    border: 1px solid #00F5D4;
    border-radius: 6px;
    font-family: 'Courier New', Courier, monospace;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    box-shadow: 0 0 12px rgba(0, 245, 212, 0.25);
    transition: all 0.28s cubic-bezier(0.25, 0.8, 0.25, 1);
}

div.stButton > button::before,
div.stDownloadButton > button::before,
div[data-testid="stFormSubmitButton"] > button::before {
    content: "";
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(120deg, transparent, rgba(255, 255, 255, 0.45), transparent);
    transition: left 0.45s ease;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {
    background: #00F5D4;
    color: #050811;
    border-color: #FFFFFF;
    transform: translateY(-2px);
    box-shadow: 0 0 24px rgba(0, 245, 212, 0.8), 0 0 42px rgba(168, 85, 247, 0.4);
}

div.stButton > button:hover::before,
div.stDownloadButton > button:hover::before,
div[data-testid="stFormSubmitButton"] > button:hover::before {
    left: 100%;
}

div.stButton > button:active,
div.stDownloadButton > button:active,
div[data-testid="stFormSubmitButton"] > button:active {
    transform: translateY(0px);
}

/* Telemetry Metric Cards */
[data-testid="stMetric"] {
    background: rgba(11, 17, 32, 0.82);
    border: 1px solid rgba(168, 85, 247, 0.4);
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    box-shadow: 0 0 18px rgba(168, 85, 247, 0.14);
}

[data-testid="stMetricValue"] {
    color: #00F5D4 !important;
    font-weight: 800 !important;
}

/* Glowing Inputs & Textareas */
textarea, input {
    background-color: rgba(11, 17, 32, 0.9) !important;
    border: 1px solid rgba(0, 245, 212, 0.3) !important;
    color: #E2E8F0 !important;
    font-family: 'Courier New', Courier, monospace !important;
}

/* Mobile Responsive Optimizations */
@media (max-width: 768px) {
    .block-container {
        padding-top: 1.2rem !important;
        padding-left: 0.85rem !important;
        padding-right: 0.85rem !important;
    }
    .hud-hero {
        padding: 1rem 1.1rem;
    }
    .hud-title {
        font-size: 1.5rem;
        letter-spacing: 1px;
    }
    .hud-subtitle {
        font-size: 0.8rem;
    }
    .holo-panel {
        padding: 0.85rem 1rem;
        font-size: 0.85rem;
    }
    div.stButton > button,
    div.stDownloadButton > button,
    div[data-testid="stFormSubmitButton"] > button {
        width: 100% !important;
        min-height: 46px !important;
        font-size: 0.9rem !important;
    }
    textarea, input {
        font-size: 16px !important;
    }
    [data-testid="stMetric"] {
        margin-bottom: 0.5rem;
    }
}

/* === CYBER HUD MOTION & ANIMATIONS === */
@keyframes gridDrift {
    0% { background-position: 0 0, 0 0, 0 0, 0 0; }
    100% { background-position: 0 0, 0 0, 40px 40px, 40px 40px; }
}

@keyframes titleShimmer {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 0 12px rgba(0, 245, 212, 0.25); transform: scale(1); }
    50% { box-shadow: 0 0 26px rgba(0, 245, 212, 0.65); transform: scale(1.015); }
}

@keyframes fadeSlideUp {
    from { opacity: 0; transform: translateY(12px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes coreRadar {
    0%, 100% { stroke-opacity: 1; filter: drop-shadow(0 0 4px #00F5D4); }
    50% { stroke-opacity: 0.45; filter: drop-shadow(0 0 12px #A855F7); }
}

.stApp {
    animation: gridDrift 18s linear infinite;
}

.hud-title {
    background-size: 200% auto !important;
    animation: titleShimmer 6s ease infinite;
}

.hud-status-pill {
    animation: pulseGlow 2.8s ease-in-out infinite;
}

.holo-panel, .hud-alert-ok, .hud-alert-conflict, [data-testid="stMetric"] {
    animation: fadeSlideUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
    transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
}

.holo-panel:hover, [data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: rgba(0, 245, 212, 0.75);
    box-shadow: 0 8px 28px rgba(0, 245, 212, 0.22), inset 0 0 16px rgba(168, 85, 247, 0.12);
}

svg circle:first-of-type {
    animation: coreRadar 3s ease-in-out infinite;
}

/* === NEXT-LEVEL SCI-FI HUD MOTION === */
@keyframes scanlineSweep {
    0% { top: -30%; opacity: 0; }
    20% { opacity: 0.7; }
    80% { opacity: 0.7; }
    100% { top: 130%; opacity: 0; }
}

@keyframes borderBreathe {
    0%, 100% { border-color: rgba(0, 245, 212, 0.35); box-shadow: 0 0 22px rgba(0, 245, 212, 0.12); }
    50% { border-color: rgba(168, 85, 247, 0.75); box-shadow: 0 0 38px rgba(168, 85, 247, 0.28); }
}

@keyframes dataStream {
    to { stroke-dashoffset: -28; }
}

@keyframes floatSlow {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-4px); }
}

.hud-hero {
    position: relative;
    overflow: hidden;
    animation: borderBreathe 5s ease-in-out infinite;
}

.hud-hero::after {
    content: "";
    position: absolute;
    left: 0;
    top: -30%;
    width: 100%;
    height: 28%;
    background: linear-gradient(180deg, transparent, rgba(0, 245, 212, 0.14), transparent);
    pointer-events: none;
    animation: scanlineSweep 4.5s cubic-bezier(0.4, 0, 0.2, 1) infinite;
}

/* Staggered Entrance for Metric Cards */
[data-testid="column"]:nth-child(1) [data-testid="stMetric"] { animation-delay: 0.05s; }
[data-testid="column"]:nth-child(2) [data-testid="stMetric"] { animation-delay: 0.14s; }
[data-testid="column"]:nth-child(3) [data-testid="stMetric"] { animation-delay: 0.23s; }
[data-testid="column"]:nth-child(4) [data-testid="stMetric"] { animation-delay: 0.32s; }

[data-testid="stMetricValue"] {
    display: inline-block;
    animation: floatSlow 3.4s ease-in-out infinite;
}

/* Live Flowing Data Lines in Neural Lore Graph */
svg line {
    animation: dataStream 1.4s linear infinite;
}

/* Smooth Input Focus Glow */
textarea:focus, input:focus {
    border-color: #00F5D4 !important;
    box-shadow: 0 0 18px rgba(0, 245, 212, 0.35), inset 0 0 8px rgba(168, 85, 247, 0.15) !important;
    transition: all 0.25s ease !important;
}

/* Progress Bar Shimmer */
div[data-testid="stProgress"] > div > div > div {
    background: linear-gradient(90deg, #00F5D4, #38BDF8, #A855F7, #00F5D4) !important;
    background-size: 200% 100% !important;
    animation: titleShimmer 3s linear infinite !important;
}

/* === FULL-APP GLOBAL PAGE & COMPONENT ANIMATIONS === */
@keyframes pageWarpIn {
    0% { opacity: 0; transform: translateY(14px) scale(0.992); filter: blur(3px); }
    100% { opacity: 1; transform: translateY(0) scale(1); filter: blur(0); }
}

@keyframes headerSlideIn {
    0% { opacity: 0; transform: translateX(-16px); }
    100% { opacity: 1; transform: translateX(0); }
}

@keyframes underlineExpand {
    0% { width: 0%; opacity: 0.3; }
    100% { width: 100%; opacity: 1; }
}

/* Smooth Page Transition on Every Tab Switch */
section.main .block-container {
    animation: pageWarpIn 0.42s cubic-bezier(0.22, 1, 0.36, 1) both;
}

/* Animated Headers Across All 10 Pages */
section.main h1, section.main h2, section.main h3 {
    position: relative;
    animation: headerSlideIn 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
}

section.main h2::after {
    content: "";
    display: block;
    height: 2px;
    margin-top: 6px;
    background: linear-gradient(90deg, #00F5D4, #A855F7, transparent);
    animation: underlineExpand 0.75s ease-out both;
}

/* Animate All Forms, Expanders & Selectboxes Across Every Page */
[data-testid="stForm"],
[data-testid="stExpander"],
div[data-baseweb="select"] > div,
[data-testid="stFileUploader"] {
    background-color: rgba(11, 17, 32, 0.78) !important;
    border: 1px solid rgba(0, 245, 212, 0.25) !important;
    border-radius: 10px !important;
    animation: fadeSlideUp 0.48s cubic-bezier(0.22, 1, 0.36, 1) both;
    transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease !important;
}

[data-testid="stForm"]:hover,
[data-testid="stExpander"]:hover,
[data-testid="stFileUploader"]:hover {
    border-color: rgba(0, 245, 212, 0.65) !important;
    box-shadow: 0 6px 24px rgba(0, 245, 212, 0.16), inset 0 0 12px rgba(168, 85, 247, 0.08) !important;
}

/* Staggered Column Cascade (Plot Builder, Alt Endings, Audit Split View) */
[data-testid="column"]:nth-child(1) { animation: fadeSlideUp 0.38s ease 0.04s both; }
[data-testid="column"]:nth-child(2) { animation: fadeSlideUp 0.38s ease 0.11s both; }
[data-testid="column"]:nth-child(3) { animation: fadeSlideUp 0.38s ease 0.18s both; }
[data-testid="column"]:nth-child(4) { animation: fadeSlideUp 0.38s ease 0.25s both; }

/* Animated Alerts (Info, Success, Warning, Error) on Every Page */
[data-testid="stAlert"] {
    animation: headerSlideIn 0.4s cubic-bezier(0.22, 1, 0.36, 1) both;
    border-radius: 8px !important;
    backdrop-filter: blur(8px);
}

/* Navigation Pills Tactile Bounce */
button[kind="segmented_control"],
button[kind="segmented_controlActive"] {
    transition: all 0.22s cubic-bezier(0.34, 1.56, 0.64, 1) !important;
}

button[kind="segmented_control"]:hover,
button[kind="segmented_controlActive"]:hover {
    transform: translateY(-2px) scale(1.03);
}

/* Custom Cyber HUD Top Toolbar (replaces blank Streamlit header) */
header[data-testid="stHeader"] {
    background: rgba(5, 8, 17, 0.88) !important;
    backdrop-filter: blur(12px) !important;
    border-bottom: 1px solid rgba(0, 245, 212, 0.25) !important;
}

header[data-testid="stHeader"]::before {
    content: "💠 LOREGUARD AI  //  SCREENPLAY & CANON ENGINE";
    position: absolute;
    left: 3.5rem;
    top: 50%;
    transform: translateY(-50%);
    font-family: 'Courier New', Courier, monospace;
    font-size: 0.85rem;
    font-weight: 700;
    letter-spacing: 1.5px;
    color: #00F5D4;
    text-shadow: 0 0 10px rgba(0, 245, 212, 0.45);
    pointer-events: none;
}

@media (max-width: 768px) {
    header[data-testid="stHeader"]::before {
        content: "💠 LOREGUARD AI";
        left: 3rem;
        font-size: 0.78rem;
    }
}

/* === HIGHLIGHTED SIDEBAR MODULE BUTTONS === */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 0.42rem !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(11, 17, 32, 0.72) !important;
    border: 1px solid rgba(0, 245, 212, 0.18) !important;
    border-radius: 8px !important;
    padding: 0.5rem 0.75rem !important;
    margin: 0 !important;
    width: 100% !important;
    cursor: pointer !important;
    transition: all 0.25s cubic-bezier(0.22, 1, 0.36, 1) !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(0, 245, 212, 0.1) !important;
    border-color: rgba(0, 245, 212, 0.55) !important;
    transform: translateX(4px) !important;
}

/* Active Selected Sidebar Tab Highlight */
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(90deg, rgba(0, 245, 212, 0.24), rgba(168, 85, 247, 0.28)) !important;
    border: 1px solid #00F5D4 !important;
    border-left: 4px solid #00F5D4 !important;
    box-shadow: 0 0 18px rgba(0, 245, 212, 0.38), inset 0 0 10px rgba(168, 85, 247, 0.2) !important;
    transform: translateX(4px) !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {
    color: #00F5D4 !important;
    font-weight: 800 !important;
    letter-spacing: 0.8px !important;
    text-shadow: 0 0 8px rgba(0, 245, 212, 0.5) !important;
}

/* === ALWAYS-VISIBLE GLOWING SIDEBAR TOGGLE BUTTON === */
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"],
button[kind="headerNoPadding"] {
    opacity: 1 !important;
    visibility: visible !important;
    background: linear-gradient(90deg, rgba(0, 245, 212, 0.22), rgba(168, 85, 247, 0.25)) !important;
    border: 1px solid #00F5D4 !important;
    border-radius: 8px !important;
    box-shadow: 0 0 14px rgba(0, 245, 212, 0.45) !important;
    color: #00F5D4 !important;
    transition: all 0.25s ease !important;
}

[data-testid="stSidebarCollapsedControl"]:hover,
[data-testid="collapsedControl"]:hover,
button[kind="headerNoPadding"]:hover {
    background: #00F5D4 !important;
    color: #050811 !important;
    transform: scale(1.08) !important;
    box-shadow: 0 0 22px rgba(0, 245, 212, 0.85) !important;
}

[data-testid="stSidebarCollapsedControl"] svg,
[data-testid="collapsedControl"] svg {
    fill: currentColor !important;
    width: 1.25rem !important;
    height: 1.25rem !important;
}

/* === STRICT CURSOR & SELECTION RULES (EDIT POINTER ONLY ON INPUTS) === */
.stApp,
section.main h1, section.main h2, section.main h3, section.main p,
.hud-hero, .hud-hero *,
.holo-panel, .hud-alert-ok, .hud-alert-conflict,
[data-testid="stMetric"], [data-testid="stMetric"] * {
    cursor: default !important;
    user-select: none !important;
}

/* Hide Streamlit's hover link icon on headings */
section.main h1 a, section.main h2 a, section.main h3 a {
    display: none !important;
}

/* Pointer cursor on clickable controls */
button, a, label, [role="button"], [data-baseweb="select"], [data-baseweb="select"] * {
    cursor: pointer !important;
}

/* Text-editing I-beam cursor ONLY where user can actually write */
textarea, input[type="text"], input[type="password"] {
    cursor: text !important;
    user-select: text !important;
}
</style>







""", unsafe_allow_html=True)

MEMORY_FILE = Path(__file__).parent / "memory.json"
import hashlib
USERS_FILE = Path(__file__).parent / "users.json"

def _hash_pin(pin: str) -> str:
    return hashlib.sha256(pin.strip().encode("utf-8")).hexdigest()

def _load_users() -> dict:
    if USERS_FILE.exists():
        try:
            return json.loads(USERS_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}

def _save_users(users: dict) -> None:
    USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")

def get_user_memory_path() -> Path:
    user = st.session_state.get("current_user")
    if user:
        safe = re.sub(r"[^a-zA-Z0-9_-]", "_", user.lower())
        return Path(__file__).parent / f"memory_{safe}.json"
    return MEMORY_FILE

if "current_user" not in st.session_state:
    st.session_state.current_user = None

@st.cache_data(show_spinner=False)
def cached_load_memory(path_str: str) -> dict:
    return load_memory(path_str)

def has_api_key() -> bool:
    try:
        if st.secrets.get("GEMINI_API_KEY"):
            return True
    except Exception:
        pass
    import os
    return bool(os.getenv("GEMINI_API_KEY"))


# ==========================================
# 2. LOAD MEMORY & SESSION STATE
# ==========================================

if "memory" not in st.session_state:
    if st.session_state.get("current_user"):
        st.session_state.memory = cached_load_memory(str(get_user_memory_path()))
    else:
        st.session_state.memory = copy.deepcopy(DEFAULT_MEMORY)

if "screenplay" not in st.session_state:
    st.session_state.screenplay = ""

if "branches" not in st.session_state:
    st.session_state.branches = []

if "report" not in st.session_state:
    st.session_state.report = None

memory = st.session_state.memory


def render_lore_graph(mem: dict) -> str:
    import math
    chars = list((mem.get("characters") or {}).items())
    facts = mem.get("established_facts") or []
    w, h, cx, cy = 860, 480, 430, 290
    nodes = [(cx, cy, "CANON CORE", "#00F5D4", 24)]
    edges = []
    for i, (cname, prof) in enumerate(chars):
        ang = (2 * math.pi * i / max(1, len(chars))) - math.pi / 2
        px, py = int(cx + 120 * math.cos(ang)), int(cy + 100 * math.sin(ang))
        edges.append((cx, cy, px, py, "rgba(0,245,212,0.5)"))
        nodes.append((px, py, cname, "#A855F7", 18))
        sats = [f"trait: {t}" for t in prof.get("traits", [])[:2]] + [
            f"{f.get('predicate')}: {f.get('value')}" for f in facts
            if str(f.get("subject", "")).strip().lower() == cname.strip().lower()
        ]
        sats = sats[:4]
        for j, lbl in enumerate(sats):
            sa = ang + (j - (len(sats) - 1) / 2) * 0.85
            sx = max(95, min(w - 95, int(px + 165 * math.cos(sa))))
            sy = max(40, min(h - 40, int(py + 135 * math.sin(sa))))
            edges.append((px, py, sx, sy, "rgba(168,85,247,0.45)"))
            nodes.append((sx, sy, lbl[:24], "#38BDF8", 11))
    out = [f'<svg viewBox="0 0 {w} {h}" style="width:100%;max-height:470px;background:#080d1a;border:1px solid #00F5D4;border-radius:12px;">']
    for x1, y1, x2, y2, c in edges:
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    for x, y, l, c, r in nodes:
        txt = html.escape(str(l))
        bw = max(64, len(txt) * 7 + 14)
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#050811" stroke="{c}" stroke-width="2.5"/>')
        out.append(f'<rect x="{x - bw//2}" y="{y + r + 4}" width="{bw}" height="18" rx="4" fill="#050811" stroke="{c}" stroke-width="0.8"/>')
        out.append(f'<text x="{x}" y="{y + r + 16}" fill="#E2E8F0" font-size="11" font-family="monospace" text-anchor="middle">{txt}</text>')
    return "".join(out) + "</svg>"

def persist_memory():
    save_memory(st.session_state.memory, get_user_memory_path()); cached_load_memory.clear()


# ==========================================
# 3. APPLICATION HEADER (CYBER HUD BANNER)
# ==========================================

st.markdown("""
<div class="hud-hero">
    <div class="hud-title">💠 LOREGUARD // AI</div>
    <div class="hud-subtitle">Intelligent Narrative Co-Writer & Deterministic Canon Verification Core</div>
    <div class="hud-status-pill">● SYSTEM ONLINE // GENERATION & LORE AUDIT ENGINE ACTIVE</div>
</div>
""", unsafe_allow_html=True)


# ==========================================
# 4. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown("## 💠 LOREGUARD HUD")
with st.sidebar.expander(f"👤 {st.session_state.current_user or 'Guest Writer'}", expanded=(st.session_state.current_user is None)):
    if st.session_state.current_user:
        st.caption(f"Signed in as **{st.session_state.current_user}**")
        if st.button("🚪 Sign Out", use_container_width=True):
            st.session_state.current_user = None
            st.session_state.memory = cached_load_memory(str(MEMORY_FILE))
            st.session_state.branches = []
            st.session_state.report = None
            st.rerun()
    else:
        auth_mode = st.radio("Account", ["Sign In", "New Profile"], horizontal=True, label_visibility="collapsed")
        u_name = st.text_input("Username", placeholder="e.g. abara ka dabra", key="auth_user")
        u_pin = st.text_input("4-Digit PIN", type="password", placeholder="••••", key="auth_pin")
        if st.button("Continue", use_container_width=True):
            uname = u_name.strip()
            if not uname or len(u_pin.strip()) < 4:
                st.warning("Enter username & 4+ digit PIN.")
            else:
                users = _load_users()
                key = uname.lower()
                if auth_mode == "New Profile":
                    if key in users:
                        st.error("Username taken. Switch to Sign In.")
                    else:
                        users[key] = {"name": uname, "pin": _hash_pin(u_pin)}
                        _save_users(users)
                        st.session_state.current_user = uname
                        st.session_state.memory = cached_load_memory(str(get_user_memory_path()))
                        st.toast(f"Welcome, {uname}!")
                        st.rerun()
                else:
                    if key in users and users[key]["pin"] == _hash_pin(u_pin):
                        st.session_state.current_user = users[key]["name"]
                        st.session_state.memory = cached_load_memory(str(get_user_memory_path()))
                        st.toast(f"Welcome back, {users[key]['name']}!")
                        st.rerun()
                    else:
                        st.error("Invalid username or PIN.")

PAGES = [
    "Home",
    "Dashboard",
    "Plot Builder",
    "Screenplay Generator",
    "Alternative Endings",
    "Character Studio",
    "Lore Manager",
    "Consistency Report",
    "Story Branches",
    "My Stories",
    "Studio Settings",
]
SHORT_LABELS = {
    "Home": "🏠 Home",
    "Dashboard": "🌐 Hub",
    "Plot Builder": "📐 Plot",
    "Screenplay Generator": "✍️ Write",
    "Alternative Endings": "🎭 Endings",
    "Character Studio": "👥 Chars",
    "Lore Manager": "📚 Lore",
    "Consistency Report": "🔍 Audit",
    "Story Branches": "🌳 Branches",
    "My Stories": "🗂️ Archive",
    "Studio Settings": "⚙️ Settings",
}
if "active_page" not in st.session_state:
    st.session_state.active_page = "Home"

def _sync_from_sidebar():
    st.session_state.active_page = st.session_state.sidebar_nav

def _sync_from_top():
    if st.session_state.get("top_nav"):
        st.session_state.active_page = st.session_state.top_nav

st.sidebar.radio(
    "SYSTEM MODULES",
    PAGES,
    index=PAGES.index(st.session_state.active_page),
    key="sidebar_nav",
    on_change=_sync_from_sidebar,
)

if hasattr(st, "segmented_control"):
    st.segmented_control(
        "Quick Navigation",
        options=PAGES,
        format_func=lambda x: SHORT_LABELS[x],
        default=st.session_state.active_page,
        key="top_nav",
        on_change=_sync_from_top,
        label_visibility="collapsed",
    )
else:
    cols = st.columns(len(PAGES))
    for i, pg in enumerate(PAGES):
        if cols[i].button(SHORT_LABELS[pg], key=f"qnav_{i}", use_container_width=True):
            st.session_state.active_page = pg
            st.rerun()

page = st.session_state.active_page

st.sidebar.divider()
st.sidebar.caption("UNIVERSE BACKUP // MEMORY.JSON")
st.sidebar.download_button(
    "💾 Export Universe (.json)",
    data=json.dumps(st.session_state.memory, indent=2, ensure_ascii=False),
    file_name="loreguard_universe.json",
    mime="application/json",
    use_container_width=True,
)
uploaded_mem = st.sidebar.file_uploader(
    "📂 Import Universe (.json)",
    type=["json"],
    key="mem_uploader",
)
if uploaded_mem is not None:
    try:
        imported = json.loads(uploaded_mem.getvalue().decode("utf-8"))
        if not isinstance(imported, dict) or not any(
            k in imported for k in ("characters", "established_facts", "world_rules")
        ):
            st.sidebar.error("Invalid universe JSON format.")
        elif st.sidebar.button("✅ Apply Imported Universe", use_container_width=True):
            for k in ("characters", "established_facts", "world_rules", "scene_history"):
                imported.setdefault(k, {} if k == "characters" else [])
            st.session_state.memory = imported
            persist_memory()
            st.toast("📂 Custom universe imported!")
            st.rerun()
    except Exception as e:
        st.sidebar.error(f"Could not read JSON: {e}")

st.sidebar.caption("CANON CORE // STORYTELLING WORKSPACE")
st.sidebar.divider()
if has_api_key():
    st.sidebar.success("🔑 API Key active via st.secrets")
else:
    st.sidebar.error("⚠️ GEMINI_API_KEY missing in st.secrets")
if st.sidebar.button("🔄 Reload Cache", use_container_width=True):
    cached_load_memory.clear()
    st.session_state.memory = cached_load_memory(str(get_user_memory_path()))
    st.rerun()


# ==========================================
# 5. AESTHETIC LANDING PAGE (HOME)
# ==========================================

if page == "Home":

    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(11, 17, 32, 0.92) 0%, rgba(28, 16, 56, 0.88) 55%, rgba(6, 40, 48, 0.88) 100%); border: 1px solid rgba(0, 245, 212, 0.45); border-radius: 16px; padding: 2.6rem 2.2rem; box-shadow: 0 12px 45px rgba(0, 245, 212, 0.14), inset 0 0 30px rgba(168, 85, 247, 0.12); margin-bottom: 1.6rem; position: relative; overflow: hidden;">
        <div style="font-family: 'Courier New', monospace; color: #00F5D4; font-size: 0.82rem; letter-spacing: 2.5px; text-transform: uppercase; margin-bottom: 0.6rem;">
            ✦ NEXT-GEN AI SCREENWRITING &amp; CONTINUITY STUDIO
        </div>
        <h1 style="font-size: 2.7rem; font-weight: 900; line-height: 1.15; margin: 0 0 0.9rem 0; background: linear-gradient(90deg, #FFFFFF 0%, #00F5D4 48%, #A855F7 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            Write Cinema-Grade Scripts Without Breaking Your Story World.
        </h1>
        <p style="font-family: 'Segoe UI', sans-serif; color: #CBD5E1; font-size: 1.08rem; max-width: 760px; line-height: 1.65; margin-bottom: 1.4rem;">
            Draft multi-branch scenes, dictate dialogue by voice, architect six-stage dramatic arcs, and verify every line against your deterministic Canon Memory Engine in real time.
        </p>
        <div style="display: flex; flex-wrap: wrap; gap: 10px; font-family: 'Courier New', monospace; font-size: 0.8rem;">
            <span style="padding: 5px 12px; border-radius: 999px; background: rgba(0,245,212,0.14); border: 1px solid rgba(0,245,212,0.5); color: #00F5D4;">⚡ GEMINI MULTIMODAL ENGINE</span>
            <span style="padding: 5px 12px; border-radius: 999px; background: rgba(168,85,247,0.16); border: 1px solid rgba(168,85,247,0.5); color: #E9D5FF;">🔍 DETERMINISTIC CANON AUDIT</span>
            <span style="padding: 5px 12px; border-radius: 999px; background: rgba(56,189,248,0.14); border: 1px solid rgba(56,189,248,0.5); color: #BAE6FD;">🎙️ VOICE DICTATION &amp; TABLE READ</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    cta1, cta2, cta3 = st.columns([1.2, 1.2, 1])
    with cta1:
        if st.button("🚀 Enter Command Dashboard", type="primary", use_container_width=True):
            st.session_state.active_page = "Dashboard"
            st.rerun()
    with cta2:
        if st.button("✍️ Open AI Screenplay Co-Writer", use_container_width=True):
            st.session_state.active_page = "Screenplay Generator"
            st.rerun()
    with cta3:
        if st.button("📐 Launch Plot Builder", use_container_width=True):
            st.session_state.active_page = "Plot Builder"
            st.rerun()

    st.divider()
    st.subheader("✨ Studio Capabilities")

    r1c1, r1c2, r1c3 = st.columns(3)
    with r1c1:
        st.markdown("""
        <div class="holo-panel" style="min-height: 175px;">
            <strong style="color:#00F5D4; font-size:1.05rem;">🎬 Multi-Branch Scene Synthesis</strong><br/><br/>
            Generate 3 parallel screenplay directions (Suspense, Subtext Dialogue, High-Stakes Cliffhanger) with automatic model fallback.
        </div>
        """, unsafe_allow_html=True)
    with r1c2:
        st.markdown("""
        <div class="holo-panel" style="min-height: 175px;">
            <strong style="color:#A855F7; font-size:1.05rem;">🔍 Cited Continuity Auditor</strong><br/><br/>
            Catch plot holes and character contradictions with exact Fact &amp; Rule IDs (F-001, R-001) and 1-click AI auto-repair.
        </div>
        """, unsafe_allow_html=True)
    with r1c3:
        st.markdown("""
        <div class="holo-panel" style="min-height: 175px;">
            <strong style="color:#38BDF8; font-size:1.05rem;">🎙️ Voice Studio &amp; Table Read</strong><br/><br/>
            Speak raw ideas into formatted Hollywood sluglines and listen to live multilingual audio playback of your script.
        </div>
        """, unsafe_allow_html=True)

    r2c1, r2c2, r2c3 = st.columns(3)
    with r2c1:
        st.markdown("""
        <div class="holo-panel" style="min-height: 175px;">
            <strong style="color:#00F5D4; font-size:1.05rem;">📐 Six-Stage Dramatic Arc</strong><br/><br/>
            Map Introduction, Inciting Incident, Rising Action, Climax, Falling Action, and Resolution with AI beat outlining.
        </div>
        """, unsafe_allow_html=True)
    with r2c2:
        st.markdown("""
        <div class="holo-panel" style="min-height: 175px;">
            <strong style="color:#A855F7; font-size:1.05rem;">🎭 Canon-Audited Endings</strong><br/><br/>
            Compare Happy, Sad, Unexpected Twist, and Open endings side by side—each verified against your story rules.
        </div>
        """, unsafe_allow_html=True)
    with r2c3:
        st.markdown("""
        <div class="holo-panel" style="min-height: 175px;">
            <strong style="color:#38BDF8; font-size:1.05rem;">🌐 Multilingual &amp; Pro Export</strong><br/><br/>
            Write in English, Bengali, Hindi, Spanish, or French and export production-ready .FOUNTAIN, .PDF, and .JSON files.
        </div>
        """, unsafe_allow_html=True)

elif page == "Dashboard":

    st.header("🌐 Command Dashboard")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Saved Stories", len(list_archived_stories()))
    col2.metric("Characters Indexed", len(memory.get("characters", {})))
    col3.metric("Established Facts", len(memory.get("established_facts", [])))
    col4.metric("Active Story Branches", len(st.session_state.branches))

    # Universe Readiness Progress Tracker
    has_chars = bool(memory.get("characters"))
    has_canon = bool(memory.get("established_facts") or memory.get("world_rules"))
    has_arc = bool(isinstance(memory.get("plot_arc"), dict) and any(memory["plot_arc"].values()))
    has_script = bool(st.session_state.screenplay.strip())
    steps_done = sum([has_chars, has_canon, has_arc, has_script])
    pct = int((steps_done / 4) * 100)

    st.caption(f"🎯 UNIVERSE READINESS // {pct}% COMPLETE ({steps_done}/4 MILESTONES)")
    st.progress(pct / 100)
    m1, m2, m3, m4 = st.columns(4)
    m1.caption(f"{'✅' if has_chars else '⬜'} 1. Add Character")
    m2.caption(f"{'✅' if has_canon else '⬜'} 2. Lock Canon Rule")
    m3.caption(f"{'✅' if has_arc else '⬜'} 3. 6-Stage Plot Arc")
    m4.caption(f"{'✅' if has_script else '⬜'} 4. Draft & Audit Scene")

    qa1, qa2, qa3, qa4 = st.columns(4)
    if qa1.button("✍️ Co-Writer", use_container_width=True):
        st.session_state.active_page = "Screenplay Generator"; st.rerun()
    if qa2.button("📐 Plot Builder", use_container_width=True):
        st.session_state.active_page = "Plot Builder"; st.rerun()
    if qa3.button("🎭 Alt Endings", use_container_width=True):
        st.session_state.active_page = "Alternative Endings"; st.rerun()
    if qa4.button("🗂️ My Stories", use_container_width=True):
        st.session_state.active_page = "My Stories"; st.rerun()

    st.divider()

    col_demo1, col_demo2, col_demo3 = st.columns([2, 1, 1])
    with col_demo1:
        st.caption("Start fresh from zero or load a pre-built Kolkata Noir Mystery universe in 1 click.")
    with col_demo3:
        if st.button("🧹 Reset Workspace (0)", use_container_width=True):
            st.session_state.memory = copy.deepcopy(DEFAULT_MEMORY)
            st.session_state.screenplay = ""
            st.session_state.branches = []
            st.session_state.report = None
            if st.session_state.get("current_user"):
                persist_memory()
            st.toast("🧹 Workspace reset to 0!")
            st.rerun()
    with col_demo2:
        if st.button("🚀 Load Sample Story World", use_container_width=True):
            memory["characters"] = {
                "Mira": {
                    "description": "Sharp, observant private detective investigating old colonial archives in Kolkata.",
                    "traits": ["observant", "calm", "analytical"],
                    "contradictory_traits": {"reckless": ["calm"]},
                    "known_facts": {"occupation": "detective", "lives_in": "Kolkata", "knows_language": "French"},
                },
                "Arjun": {
                    "description": "Secretive senior archivist who guards restricted manuscripts at the National Library.",
                    "traits": ["secretive", "loyal", "cautious"],
                    "contradictory_traits": {"careless": ["cautious"]},
                    "known_facts": {"occupation": "archivist", "lives_in": "Kolkata", "knows_language": "Bengali"},
                },
            }
            memory["established_facts"] = [
                {"id": "F-001", "subject": "Mira", "predicate": "occupation", "value": "detective", "severity": "high"},
                {"id": "F-002", "subject": "Mira", "predicate": "lives_in", "value": "Kolkata", "severity": "high"},
                {"id": "F-003", "subject": "Mira", "predicate": "knows_language", "value": "French", "severity": "high"},
                {"id": "F-004", "subject": "Arjun", "predicate": "occupation", "value": "archivist", "severity": "high"},
            ]
            memory["world_rules"] = [
                {"id": "R-001", "description": "Restricted archive vaults can only be opened after midnight with dual keys.", "severity": "high"},
                {"id": "R-002", "description": "All coded letters in the 1920s collection are written in French.", "severity": "high"},
            ]
            persist_memory()
            st.toast("🚀 Sample Mystery World loaded! Go to Write to generate or test contradictions.")
            st.rerun()

    st.subheader("🕸️ Neural Lore Graph")
    if memory.get("characters"):
        st.markdown(render_lore_graph(memory), unsafe_allow_html=True)
    else:
        st.info("Click **🚀 Load Sample Story World** above or add characters to visualize your Canon Graph.")

    st.subheader("🧬 Character Matrix")
    characters = memory.get("characters", {})

    if characters:
        for name, profile in characters.items():
            with st.expander(f"◈ {name}"):
                desc = html.escape(profile.get("description", "No description"))
                traits_str = html.escape(", ".join(profile.get("traits", [])) or "None")
                st.markdown(
                    f'<div class="holo-panel"><strong>BIO:</strong> {desc}\n<strong>TRAITS:</strong> {traits_str}</div>',
                    unsafe_allow_html=True
                )
    else:
        st.info("No characters created yet.")

    st.subheader("⚡ Active World Rules")
    for rule in memory.get("world_rules", []):
        rule_text = html.escape(rule.get("description", rule.get("id", "Rule")))
        st.markdown(f'<div class="hud-alert-ok">▸ {rule_text}</div>', unsafe_allow_html=True)


# ==========================================
# 6. CHARACTER STUDIO
# ==========================================

    st.subheader("📜 Scene Timeline History")
    hist = memory.get("scene_history", [])
    if not hist:
        st.info("No scenes committed yet. Click **✅ Commit Scene to Timeline** in Screenplay Generator.")
    else:
        for sc in hist:
            acts = ", ".join(f"{a.get('character')} {a.get('action')}" for a in sc.get("actions", [])) or "No actions logged"
            st.markdown(f'<div class="holo-panel"><strong>[{html.escape(sc.get("scene_id","SCENE"))}] {html.escape(sc.get("title",""))}</strong><br/>Actions: {html.escape(acts)}</div>', unsafe_allow_html=True)

elif page == "Character Studio":

    st.header("👥 Character Studio")
    st.write("Configure character profiles, traits, and canonical attributes.")

    with st.expander("✨ 1-Click AI Character Forge", expanded=True):
        c_in, c_btn = st.columns([3, 1])
        with c_in:
            char_concept = st.text_input(
                "Character Concept",
                placeholder="e.g., A sharp-tongued Kolkata forensic botanist hiding a family secret",
                key="ai_char_concept",
            )
        with c_btn:
            st.write("")
            st.write("")
            forge_clicked = st.button("🪄 Forge Character", type="primary", use_container_width=True)

        if forge_clicked:
            if not char_concept.strip():
                st.warning("Enter a short character concept first.")
            else:
                with st.spinner("Forging character profile & canon facts..."):
                    try:
                        lang = st.session_state.get("studio_language", "English")
                        prof = generate_character_profile(char_concept, memory, language=lang)
                        cname = prof["name"]
                        chars_dict = memory.setdefault("characters", {})
                        chars_dict[cname] = {
                            "description": prof["description"],
                            "traits": prof["traits"],
                            "contradictory_traits": prof["contradictory_traits"],
                            "known_facts": prof["known_facts"],
                        }
                        facts_list = memory.setdefault("established_facts", [])
                        for pred, val in prof["known_facts"].items():
                            if str(val).strip():
                                facts_list.append({
                                    "id": f"F-{len(facts_list) + 1:03d}",
                                    "subject": cname,
                                    "predicate": str(pred).strip(),
                                    "value": str(val).strip(),
                                    "severity": "high",
                                })
                        persist_memory()
                        st.toast(f"✨ Forged {cname} and locked canon facts!")
                        st.rerun()
                    except Exception as err:
                        st.error(f"Character generation failed: {err}")

    characters = memory.setdefault("characters", {})

    for name, profile in list(characters.items()):
        with st.expander(f"◈ Entity Profile: {name}"):
            with st.form(f"edit_{name}"):
                description = st.text_area(
                    "Description",
                    value=profile.get("description", ""),
                    key=f"description_{name}"
                )
                traits = st.text_input(
                    "Personality traits (comma separated)",
                    value=", ".join(profile.get("traits", [])),
                    key=f"traits_{name}"
                )
                facts_json = st.text_area(
                    "Known facts (JSON)",
                    value=json.dumps(profile.get("known_facts", {}), indent=2),
                    key=f"facts_{name}"
                )
                save = st.form_submit_button("Save Character", key=f"save_{name}")

                if save:
                    try:
                        known_facts = json.loads(facts_json)
                        if not isinstance(known_facts, dict):
                            raise ValueError("Known facts must be a JSON object.")

                        profile["description"] = description
                        profile["traits"] = [t.strip() for t in traits.split(",") if t.strip()]
                        profile["known_facts"] = known_facts

                        persist_memory()
                        st.success("Character matrix updated!")
                        st.rerun()
                    except (ValueError, json.JSONDecodeError) as e:
                        st.error(f"Invalid character data: {e}")

    st.divider()
    st.subheader("➕ Register New Character")

    with st.form("new_character"):
        new_name = st.text_input("Character Name")
        new_description = st.text_area("Character Description")
        new_traits = st.text_input("Personality Traits", placeholder="Brave, loyal, intelligent")
        create = st.form_submit_button("Add Character")

        if create:
            if not new_name.strip():
                st.warning("Enter a character name.")
            elif new_name.strip() in characters:
                st.warning("This character already exists.")
            else:
                characters[new_name.strip()] = {
                    "description": new_description,
                    "traits": [t.strip() for t in new_traits.split(",") if t.strip()],
                    "contradictory_traits": {},
                    "known_facts": {}
                }
                persist_memory()
                st.success("New character registered!")
                st.rerun()


# ==========================================
# 7. LORE MANAGER
# ==========================================

elif page == "Lore Manager":

    st.header("📚 Canon Lore Vault")
    st.write("Manage established facts and immutable universe laws.")

    st.subheader("Established Facts")
    facts = memory.setdefault("established_facts", [])

    for fact in facts:
        subj = html.escape(str(fact.get("subject", "")))
        pred = html.escape(str(fact.get("predicate", "")))
        val = html.escape(str(fact.get("value", "")))
        st.markdown(
            f'<div class="holo-panel"><strong>[{subj}]</strong> {pred} :: {val}</div>',
            unsafe_allow_html=True
        )

    st.divider()
    st.subheader("➕ Lock New Canon Fact")

    with st.form("add_fact"):
        subject = st.text_input("Character / Subject")
        predicate = st.text_input("Fact category", placeholder="knows_language")
        value = st.text_input("Established value", placeholder="French")
        add = st.form_submit_button("Save Fact")

        if add:
            if subject.strip() and predicate.strip() and value.strip():
                new_fact = {
                    "id": f"F-{len(facts) + 1:03d}",
                    "subject": subject.strip(),
                    "predicate": predicate.strip(),
                    "value": value.strip(),
                    "severity": "high"
                }
                facts.append(new_fact)
                persist_memory()
                st.success("Canon fact locked into memory!")
                st.rerun()
            else:
                st.warning("Complete all three fields.")

    st.divider()
    st.subheader("World Rules")
    for rule in memory.get("world_rules", []):
        st.info(rule.get("description", "Unnamed world rule"))


# ==========================================
# 8. SCREENPLAY GENERATOR
# ==========================================

elif page == "Screenplay Generator":

    st.header("✍️ Holographic Screenplay Synthesizer")

    if "scene_directive_text" not in st.session_state:
        st.session_state.scene_directive_text = ""

    if hasattr(st, "audio_input"):
        with st.expander("🎙️ Voice Scene Dictation (Speak Your Idea)", expanded=False):
            voice_clip = st.audio_input("Record scene idea or dialogue", key="voice_scene_mic")
            if voice_clip is not None:
                if st.button("📝 Transcribe Voice to Scene Directive", use_container_width=True):
                    with st.spinner("Transcribing voice via Gemini Multimodal..."):
                        try:
                            spoken = transcribe_voice_prompt(
                                voice_clip.getvalue(),
                                mime_type=voice_clip.type or "audio/wav",
                                language=st.session_state.get("studio_language", "English"),
                            )
                            existing = st.session_state.scene_directive_text.strip()
                            st.session_state.scene_directive_text = f"{existing} {spoken}".strip() if existing else spoken
                            st.toast("🎙️ Voice transcribed into Scene Directive!")
                            st.rerun()
                        except Exception as err:
                            st.error(f"Voice transcription failed: {err}")

    prompt = st.text_area(
        "Scene Directive",
        key="scene_directive_text",
        placeholder="Example: Mira discovers a hidden letter and confronts the person who betrayed her.",
        height=130
    )

    c_g, c_l = st.columns(2)
    with c_g:
        genre = st.selectbox("Narrative Genre", ["Mystery", "Drama", "Thriller", "Fantasy", "Science Fiction"])
    with c_l:
        langs = ["English", "Bengali (বাংলা)", "Hindi (हिन्दी)", "Spanish", "French"]
        cur_lang = st.session_state.get("studio_language", "English")
        sel_lang = st.selectbox("Output Language", langs, index=langs.index(cur_lang) if cur_lang in langs else 0)
        st.session_state.studio_language = sel_lang

    if st.button("Generate Screenplay", type="primary"):
        if not prompt.strip():
            st.warning("Enter a scene description.")
        else:
            with st.spinner("Synthesizing branches & scanning canon..."):
                result = generate_and_check(
                    generate_screenplay,
                    {
                        "prompt": f"{prompt} (Write in {sel_lang})" if sel_lang != "English" else prompt,
                        "genre": genre,
                        "memory": memory,
                        "characters": memory.get("characters", {}),
                        "branch_count": 3,
                    },
                    memory,
                    branches=True,
                )

            if not result["ok"]:
                st.error(result["error"])
            else:
                branch_results = result["results"]
                st.session_state.branches = branch_results
                st.session_state.report = (
                    branch_results[0]["report"] if branch_results else None
                )
                st.session_state.screenplay = "\n\n".join(
                    item["branch"].get("screenplay_text", "")
                    for item in st.session_state.branches
                    if item["branch"].get("screenplay_text")
                )
                st.success("Synthesis complete — all branches audited against canon.")

    st.divider()
    st.subheader("Screenplay Script Terminal")

    if st.button("⚡ Load Contradiction Test Scene (Demo)", use_container_width=True):
        chars = memory.setdefault("characters", {})
        if "Mira" not in chars:
            chars["Mira"] = {
                "description": "Sharp, observant private detective investigating old colonial archives in Kolkata.",
                "traits": ["observant", "calm", "analytical"],
                "contradictory_traits": {"reckless": ["calm"]},
                "known_facts": {"occupation": "detective", "lives_in": "Kolkata", "knows_language": "French"},
            }
        facts = memory.setdefault("established_facts", [])
        if not any(f.get("subject") == "Mira" and f.get("predicate") == "lives_in" for f in facts):
            facts.append({"id": f"F-{len(facts)+1:03d}", "subject": "Mira", "predicate": "lives_in", "value": "Kolkata", "severity": "high"})
        if not any(f.get("subject") == "Mira" and f.get("predicate") == "knows_language" for f in facts):
            facts.append({"id": f"F-{len(facts)+1:03d}", "subject": "Mira", "predicate": "knows_language", "value": "French", "severity": "high"})
        persist_memory()
        st.session_state.screenplay = (
            "INT. ARCHIVE READING ROOM - NIGHT\n\n"
            "Mira lives in Mumbai.\n"
            "Mira knows German.\n\n"
            "MIRA\n"
            "I translated the 1920s letter from German right before my flight from Mumbai."
        )
        st.session_state.report = audit_lore(memory, st.session_state.screenplay, memory.get("characters", {}))
        st.toast("⚡ Contradiction test scene loaded & audited! Check Consistency Report.")
        st.rerun()

    if hasattr(st, "camera_input"):
        with st.expander("📸 Scan Handwritten Notes / Script via Camera", expanded=False):
            cam_photo = st.camera_input("Take a photo of handwritten script notes or a notebook page", key="script_cam_input")
            if cam_photo is not None:
                if st.button("🔍 Scan Photo & Append to Script Editor", type="primary", use_container_width=True):
                    with st.spinner("Reading script notes via Gemini Vision..."):
                        try:
                            scanned = extract_script_from_image(
                                cam_photo.getvalue(),
                                mime_type=cam_photo.type or "image/jpeg",
                                language=st.session_state.get("studio_language", "English"),
                            )
                            cur = st.session_state.screenplay.strip()
                            st.session_state.screenplay = f"{cur}\n\n{scanned}".strip() if cur else scanned
                            st.session_state.report = None
                            st.toast("📸 Handwritten notes scanned into Script Editor!")
                            st.rerun()
                        except Exception as err:
                            st.error(f"Camera scan failed: {err}")

    if hasattr(st, "audio_input"):
        with st.expander("🎙️ Voice-to-Screenplay Direct Dictation (Append to Script)", expanded=False):
            editor_clip = st.audio_input("Speak dialogue or scene action to append directly to your script", key="voice_editor_mic")
            if editor_clip is not None:
                if st.button("🎬 Convert Voice & Append to Script Editor", type="primary", use_container_width=True):
                    with st.spinner("Formatting spoken lines into screenplay script..."):
                        try:
                            formatted_lines = dictate_screenplay_lines(
                                editor_clip.getvalue(),
                                mime_type=editor_clip.type or "audio/wav",
                                memory=memory,
                                language=st.session_state.get("studio_language", "English"),
                            )
                            cur = st.session_state.screenplay.strip()
                            st.session_state.screenplay = f"{cur}\n\n{formatted_lines}".strip() if cur else formatted_lines
                            st.session_state.report = None
                            st.toast("🎬 Voice lines formatted and appended to Script Editor!")
                            st.rerun()
                        except Exception as err:
                            st.error(f"Voice dictation failed: {err}")
    uploaded_doc = st.file_uploader(
        "📂 Upload existing draft (.txt, .md, or .pdf)",
        type=["txt", "md", "pdf"],
        key="script_doc_uploader",
    )
    if uploaded_doc is not None:
        if uploaded_doc.name.lower().endswith(".pdf"):
            from pypdf import PdfReader
            reader = PdfReader(uploaded_doc)
            extracted_txt = "\n\n".join((page.extract_text() or "") for page in reader.pages).strip()
        else:
            extracted_txt = uploaded_doc.getvalue().decode("utf-8", errors="replace").strip()
        if extracted_txt and st.button("📥 Load Uploaded Script into Editor"):
            st.session_state.screenplay = extracted_txt
            st.session_state.report = None
            st.toast(f"Loaded {uploaded_doc.name} into editor!")
            st.rerun()

    screenplay = st.text_area(
        "Edit or paste screenplay text",
        value=st.session_state.screenplay,
        height=250,
        placeholder="Paste your screenplay here..."
    )

    if screenplay != st.session_state.screenplay:
        st.session_state.screenplay = screenplay
        st.session_state.report = None

    col_check, col_dl = st.columns(2)

    with col_check:
        if st.button("Check Screenplay Consistency"):
            if not screenplay.strip():
                st.warning("Enter screenplay text first.")
            else:
                with st.spinner("Running deterministic lore scan..."):
                    st.session_state.report = audit_lore(
                        memory,
                        screenplay,
                        memory.get("characters", {})
                    )
                if not st.session_state.report.get("issues") and st.session_state.report.get("score", 0) == 100:
                    st.balloons()
                    st.success("🎉 100/100 CANON INTEGRITY VERIFIED — Zero contradictions detected!")
                else:
                    st.success("Lore scan complete!")

    if st.session_state.screenplay.strip():
        with st.expander("🌀 AI Mid-Scene Twist & Tension Injector", expanded=False):
            st.caption("Stuck mid-scene? Generate 3 canon-safe twists and inject any beat straight into your script.")
            if st.button("⚡ Suggest 3 Mid-Scene Twists", use_container_width=True):
                with st.spinner("Analyzing current scene & canon for unexpected twists..."):
                    try:
                        st.session_state.midscene_twists = suggest_midscene_twists(
                            st.session_state.screenplay,
                            memory,
                            language=st.session_state.get("studio_language", "English"),
                        )
                        st.toast("🌀 3 mid-scene twists ready!")
                    except Exception as err:
                        st.error(f"Twist generator failed: {err}")

            twists = st.session_state.get("midscene_twists") or []
            if twists:
                t_cols = st.columns(len(twists))
                for idx, (col, tw) in enumerate(zip(t_cols, twists)):
                    with col:
                        t_type = html.escape(tw.get("type", f"Twist {idx+1}"))
                        t_hook = html.escape(tw.get("hook", ""))
                        t_beat = html.escape(tw.get("screenplay_beat", ""))
                        st.markdown(
                            f'<div class="holo-panel" style="border-top:3px solid #A855F7;">'
                            f'<strong style="color:#A855F7;">🌀 {t_type}</strong><br/>'
                            f'<em style="color:#94A3B8;font-size:0.82rem;">{t_hook}</em><br/><br/>'
                            f'{t_beat}</div>',
                            unsafe_allow_html=True,
                        )
                        if st.button("⚡ Inject into Script", key=f"inject_twist_{idx}", use_container_width=True):
                            cur = st.session_state.screenplay.strip()
                            beat = tw.get("screenplay_beat", "").strip()
                            st.session_state.screenplay = f"{cur}\n\n{beat}".strip()
                            st.session_state.report = None
                            st.toast(f"⚡ Injected '{tw.get('type', 'Twist')}' into Script Editor!")
                            st.rerun()

    if st.session_state.screenplay.strip():
        with st.expander("🔊 Audio Table Read (Listen to Screenplay Playback)", expanded=False):
            lang_map = {
                "English": "en-US",
                "Bengali (বাংলা)": "bn-IN",
                "Hindi (हिन्दी)": "hi-IN",
                "Spanish": "es-ES",
                "French": "fr-FR",
            }
            cur_lang = st.session_state.get("studio_language", "English")
            bcp47 = lang_map.get(cur_lang, "en-US")
            rate = st.slider("Playback Speed", 0.7, 1.5, 1.0, 0.1, key="tts_rate")
            safe_json_text = json.dumps(st.session_state.screenplay)
            tts_html = f"""
            <div style="background: rgba(11, 17, 32, 0.92); border: 1px solid rgba(0, 245, 212, 0.4); border-radius: 10px; padding: 12px 16px; font-family: 'Courier New', monospace; color: #E2E8F0; display: flex; flex-wrap: wrap; align-items: center; gap: 10px;">
                <button id="playBtn" style="background: linear-gradient(90deg, rgba(0,245,212,0.18), rgba(168,85,247,0.22)); color: #00F5D4; border: 1px solid #00F5D4; border-radius: 6px; padding: 8px 14px; font-weight: bold; cursor: pointer; font-family: inherit;">▶️ PLAY TABLE READ</button>
                <button id="pauseBtn" style="background: rgba(56,189,248,0.15); color: #38BDF8; border: 1px solid #38BDF8; border-radius: 6px; padding: 8px 14px; font-weight: bold; cursor: pointer; font-family: inherit;">⏸️ PAUSE / RESUME</button>
                <button id="stopBtn" style="background: rgba(244,63,94,0.15); color: #FDA4AF; border: 1px solid #F43F5E; border-radius: 6px; padding: 8px 14px; font-weight: bold; cursor: pointer; font-family: inherit;">⏹️ STOP</button>
                <span id="ttsStatus" style="font-size: 0.82rem; color: #94A3B8; margin-left: auto;">Ready ({cur_lang} · {rate}x)</span>
            </div>
            <script>
                const scriptText = {safe_json_text};
                const statusEl = document.getElementById("ttsStatus");
                document.getElementById("playBtn").onclick = () => {{
                    if (!("speechSynthesis" in window)) {{
                        statusEl.textContent = "Speech synthesis not supported in this browser.";
                        return;
                    }}
                    window.speechSynthesis.cancel();
                    const utter = new SpeechSynthesisUtterance(scriptText);
                    utter.lang = "{bcp47}";
                    utter.rate = {rate};
                    utter.onstart = () => statusEl.textContent = "🎙️ Reading screenplay aloud...";
                    utter.onend = () => statusEl.textContent = "✅ Table read complete.";
                    utter.onerror = () => statusEl.textContent = "⚠️ Playback interrupted.";
                    window.speechSynthesis.speak(utter);
                }};
                document.getElementById("pauseBtn").onclick = () => {{
                    if (window.speechSynthesis.paused) {{
                        window.speechSynthesis.resume();
                        statusEl.textContent = "🎙️ Resumed playback...";
                    }} else if (window.speechSynthesis.speaking) {{
                        window.speechSynthesis.pause();
                        statusEl.textContent = "⏸️ Paused.";
                    }}
                }};
                document.getElementById("stopBtn").onclick = () => {{
                    window.speechSynthesis.cancel();
                    statusEl.textContent = "⏹️ Stopped.";
                }};
            </script>
            """
            components.html(tts_html, height=78)

    with col_dl:
        if st.session_state.screenplay:
            story_title = memory.get("story_title", "LoreGuard Screenplay")
            d1, d2, d3 = st.columns(3)
            with d1:
                st.download_button(
                    "📄 .TXT",
                    data=st.session_state.screenplay,
                    file_name="loreguard_screenplay.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            with d2:
                st.download_button(
                    "🎬 .FOUNTAIN",
                    data=to_fountain(st.session_state.screenplay, story_title),
                    file_name="loreguard_screenplay.fountain",
                    mime="text/plain",
                    use_container_width=True,
                )
            with d3:
                st.download_button(
                    "📕 .PDF",
                    data=to_screenplay_pdf(st.session_state.screenplay, story_title),
                    file_name="loreguard_screenplay.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
            if st.button("✅ Commit Scene to Timeline"):
                ext = extract_candidates(st.session_state.screenplay)
                idx = len(memory.get("scene_history", [])) + 1
                remember_scene({"scene_id": f"scene_{idx:02d}", "title": f"Scene #{idx}", "actions": ext.get("candidate_actions", [])}, memory)
                persist_memory()
                st.toast(f"✅ Committed Scene #{idx} to Timeline!")
                st.rerun()


# ==========================================
# 9. CONSISTENCY REPORT
# ==========================================

elif page == "Consistency Report":

    st.header("🔍 Canon Diagnostic Report")
    report = st.session_state.report

    if report:
        score = report.get("score", report.get("consistency_score", 0))

        col1, col2 = st.columns(2)
        col1.metric("Canon Integrity Score", f"{score}/100")
        col2.metric("Contradictions Flagged", len(report.get("issues", [])))

        st.progress(score / 100)

        if report.get("summary"):
            st.markdown(
                f'<div class="holo-panel">{html.escape(report.get("summary", ""))}</div>',
                unsafe_allow_html=True
            )

        st.subheader("Detected Anomalies")
        issues = report.get("issues", [])

        if issues:
            for issue in issues:
                sev = html.escape(str(issue.get("severity", "ALERT")).upper())
                desc = html.escape(str(issue.get("description", "Issue detected")))
                st.markdown(
                    f'<div class="hud-alert-conflict">⚠️ <strong>[{sev}]</strong> [📌 {html.escape(str(issue.get("source") or "CANON"))}] {desc}</div>',
                    unsafe_allow_html=True
                )
        else:
            st.markdown(
                '<div class="hud-alert-ok">✅ ZERO CONTRADICTIONS DETECTED // CANON VERIFIED</div>',
                unsafe_allow_html=True
            )

        st.divider()
        if issues and st.session_state.screenplay.strip():
            if st.button("🪄 Auto-Fix Contradictions", type="primary"):
                with st.spinner("Rewriting conflicting lines to match canon..."):
                    try:
                        fixed = repair_screenplay(st.session_state.screenplay, issues, memory)
                        st.session_state.screenplay = fixed
                        st.session_state.report = audit_lore(memory, fixed, memory.get("characters", {}))
                        st.toast("🪄 Contradictions fixed and re-audited!")
                        st.rerun()
                    except Exception as err:
                        st.error(f"Auto-fix failed: {err}")

        st.subheader("📑 Structured Canon Bible vs. Audited Draft")
        c1, c2 = st.columns(2)
        with c1:
            st.caption("ACTIVE CANON FACTS & RULES")
            lines = [f"[{f.get('id','FACT')}] {f.get('subject')} · {f.get('predicate')} = {f.get('value')}" for f in memory.get("established_facts", [])] + [f"[{r.get('id','RULE')}] {r.get('description')}" for r in memory.get("world_rules", [])]
            st.markdown(f'<div class="holo-panel">{html.escape(chr(10).join(lines) or "No canon facts locked.")}</div>', unsafe_allow_html=True)
        with c2:
            st.caption("AUDITED DRAFT TEXT")
            st.markdown(f'<div class="holo-panel">{html.escape(st.session_state.screenplay or "No draft text.")}</div>', unsafe_allow_html=True)
        st.divider()
        st.subheader("Extracted Candidate Facts")
        extracted = extract_candidates(st.session_state.screenplay)

        existing_keys = {
            (str(f.get("subject", "")).strip().lower(), str(f.get("predicate", "")).strip().lower(), str(f.get("value", "")).strip().lower())
            for f in memory.get("established_facts", [])
        }
        for idx, fact in enumerate(extracted["candidate_facts"]):
            subj = html.escape(str(fact["subject"]))
            pred = html.escape(str(fact["predicate"]))
            val = html.escape(str(fact["value"]))
            c_info, c_btn = st.columns([4, 1])
            with c_info:
                st.markdown(
                    f'<div class="holo-panel">▸ <strong>{subj}</strong> — {pred}: {val}</div>',
                    unsafe_allow_html=True
                )
            with c_btn:
                fkey = (str(fact["subject"]).strip().lower(), str(fact["predicate"]).strip().lower(), str(fact["value"]).strip().lower())
                if fkey in existing_keys:
                    st.button("✅ Locked", key=f"locked_{idx}", disabled=True)
                elif st.button("➕ Lock into Canon", key=f"lock_fact_{idx}"):
                    facts = memory.setdefault("established_facts", [])
                    approved = approve_candidate_fact(fact, f"F-{len(facts) + 1:03d}")
                    facts.append(approved)
                    persist_memory()
                    st.toast(f"Locked {fact['subject']} ({fact['predicate']}: {fact['value']}) into Canon!")
                    st.rerun()

        st.caption(
            f"{len(extracted['ignored_sentences'])} sentence(s) bypassed by extractor."
        )
    else:
        st.info("Generate or paste a screenplay and run the consistency checker to view a diagnostic report.")


# ==========================================
# 10. STORY BRANCHES
# ==========================================

elif page == "Story Branches":

    st.header("🌳 Multiverse Story Branches")
    st.write("Inspect and compare generated narrative timelines.")

    if st.session_state.branches:
        for i, branch_result in enumerate(st.session_state.branches):
            branch = branch_result.get("branch", {})
            report = branch_result.get("report", {})
            score = report.get("score", report.get("consistency_score", 0))
            is_ok = report.get("consistent", not report.get("issues"))
            badge = "✅ CANON OK" if is_ok else "⚠️ CONFLICT"

            with st.expander(f"Timeline Branch {i + 1} — {badge} ({score}/100)", expanded=(i == 0)):
                st.subheader(branch.get("title", f"Branch {i + 1}"))

                col1, col2 = st.columns(2)
                col1.metric("Integrity Score", f"{score}/100")
                col2.metric("Anomalies", len(report.get("issues", [])))

                if is_ok:
                    st.markdown(
                        '<div class="hud-alert-ok">✅ Timeline verified against canon memory.</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        '<div class="hud-alert-conflict">⚠️ Continuity breach detected in this timeline.</div>',
                        unsafe_allow_html=True
                    )

                if branch.get("screenplay_text"):
                    safe_script = html.escape(branch["screenplay_text"])
                    st.markdown(
                        f'<div class="holo-panel">{safe_script}</div>',
                        unsafe_allow_html=True
                    )

                for issue in report.get("issues", []):
                    msg = html.escape(str(issue.get("message", issue.get("description", "Issue detected"))))
                    st.markdown(
                        f'<div class="hud-alert-conflict">⚠️ {msg}</div>',
                        unsafe_allow_html=True
                    )

                with st.expander("Raw Telemetry JSON"):
                    st.json(branch)
    else:
        st.info("Generate a screenplay in the Screenplay Generator module to populate multiverse branches.")


elif page == "Plot Builder":
    render_plot_builder(memory, persist_memory)

elif page == "Alternative Endings":
    render_alternative_endings(memory)

elif page == "My Stories":
    render_manuscript_archive(memory, persist_memory)

elif page == "Studio Settings":
    render_studio_settings(memory, persist_memory)

# ==========================================
# 11. FOOTER
# ==========================================

st.markdown("""
<div style="margin-top: 3rem; padding: 1rem 1.4rem; border-top: 1px solid rgba(0, 245, 212, 0.25); background: rgba(11, 17, 32, 0.65); border-radius: 10px; text-align: center; font-family: 'Courier New', Courier, monospace; color: #94A3B8; font-size: 0.9rem;">
    💠 Helpdesk &amp; Support: <a href="mailto:support.josh85@gmail.com" style="color: #00F5D4; text-decoration: none; font-weight: bold;">support.josh85@gmail.com</a><br/>💼 Business &amp; Projects: <a href="mailto:ranayas2524N@gmail.com" style="color: #A855F7; text-decoration: none; font-weight: bold;">ranayas2524N@gmail.com</a>
    <div style="margin-top: 0.45rem; font-size: 0.8rem; color: #64748B;">
        © 2026 LoreGuard AI · All Rights Reserved · Built by Yashraj, Aditya Chakrabarty, Arav Chakraborty &amp; Koustubh Chowdhary
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()
st.sidebar.caption("LOREGUARD // AI CANON CORE v2.0")
st.sidebar.caption("🎧 Helpdesk: support.josh85@gmail.com")
st.sidebar.caption("💼 Business: ranayas2524N@gmail.com")
st.sidebar.caption("© 2026 LoreGuard AI. All Rights Reserved.")
