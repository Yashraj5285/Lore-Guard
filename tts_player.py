from __future__ import annotations
import json
import streamlit as st
import streamlit.components.v1 as components

def render_emotional_tts(screenplay_text: str) -> None:
    if not screenplay_text.strip():
        return
    with st.expander("🔊 Emotional Audio Table Read (Dramatic Voice Playback)", expanded=False):
        lang_map = {
            "English": "en-US",
            "Hinglish (हिन्दी + English)": "en-IN",
            "Bengali (বাংলা)": "bn-IN",
            "Hindi (हिन्दी)": "hi-IN",
            "Spanish": "es-ES",
            "French": "fr-FR",
        }
        cur_lang = st.session_state.get("studio_language", "English")
        bcp47 = lang_map.get(cur_lang, "en-US")
        c1, c2 = st.columns(2)
        with c1:
            mood = st.selectbox(
                "Dramatic Tone / Emotion Mode",
                [
                    "🎭 Auto-Detect from Cues & Punctuation",
                    "🔥 Angry / Tense Confrontation",
                    "😢 Sad / Emotional",
                    "🤫 Noir Whisper / Suspense",
                    "⚡ Excited / High-Stakes Urgency",
                ],
                key="tts_mood",
            )
        with c2:
            rate = st.slider("Base Playback Speed", 0.7, 1.5, 1.0, 0.1, key="tts_rate")

        safe_text = json.dumps(screenplay_text)
        safe_mood = json.dumps(mood)
        html_code = f"""
        <div style="background: rgba(11, 17, 32, 0.94); border: 1px solid rgba(0, 245, 212, 0.45); border-radius: 10px; padding: 12px 16px; font-family: 'Courier New', monospace; color: #E2E8F0;">
            <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 10px;">
                <button id="playBtn" style="background: linear-gradient(90deg, rgba(0,245,212,0.2), rgba(168,85,247,0.25)); color: #00F5D4; border: 1px solid #00F5D4; border-radius: 6px; padding: 8px 14px; font-weight: bold; cursor: pointer; font-family: inherit;">▶️ DRAMATIC READ</button>
                <button id="pauseBtn" style="background: rgba(56,189,248,0.15); color: #38BDF8; border: 1px solid #38BDF8; border-radius: 6px; padding: 8px 14px; font-weight: bold; cursor: pointer; font-family: inherit;">⏸️ PAUSE / RESUME</button>
                <button id="stopBtn" style="background: rgba(244,63,94,0.15); color: #FDA4AF; border: 1px solid #F43F5E; border-radius: 6px; padding: 8px 14px; font-weight: bold; cursor: pointer; font-family: inherit;">⏹️ STOP</button>
                <span id="ttsEmotionBadge" style="padding: 4px 10px; border-radius: 999px; background: rgba(168,85,247,0.2); border: 1px solid #A855F7; color: #E9D5FF; font-size: 0.76rem; font-weight: bold;">🎭 READY</span>
            </div>
            <div id="ttsStatus" style="margin-top: 8px; font-size: 0.82rem; color: #94A3B8;">Click Dramatic Read for line-by-line emotional table read ({cur_lang}).</div>
        </div>
        <script>
            const rawScript = {safe_text};
            const selectedMood = {safe_mood};
            const baseRate = {rate};
            const targetLang = "{bcp47}";
            const statusEl = document.getElementById("ttsStatus");
            const badgeEl = document.getElementById("ttsEmotionBadge");
            let queue = [];
            let isStopped = false;

            function detectEmotion(line, speaker, cue) {{
                const low = (line + " " + cue).toLowerCase();
                if (selectedMood.includes("Angry")) return {{ label: "🔥 ANGRY / TENSE", pitch: 0.88, rate: baseRate * 1.12, vol: 1.0 }};
                if (selectedMood.includes("Sad")) return {{ label: "😢 SAD / SOMBER", pitch: 0.78, rate: baseRate * 0.84, vol: 0.88 }};
                if (selectedMood.includes("Noir")) return {{ label: "🤫 NOIR SUSPENSE", pitch: 0.82, rate: baseRate * 0.88, vol: 0.78 }};
                if (selectedMood.includes("Excited")) return {{ label: "⚡ URGENT / EXCITED", pitch: 1.18, rate: baseRate * 1.16, vol: 1.0 }};

                if (/whisper|quiet|soft|secret|breath|hush/.test(low))
                    return {{ label: "🤫 WHISPER", pitch: 0.84, rate: baseRate * 0.85, vol: 0.72 }};
                if (/angr|shout|yell|furious|rage|betray|liar|stop!/.test(low) || (line.includes("!") && line === line.toUpperCase()))
                    return {{ label: "🔥 ANGRY", pitch: 0.90, rate: baseRate * 1.14, vol: 1.0 }};
                if (/sad|cry|tear|sorry|grief|miss|die|dead|lost/.test(low))
                    return {{ label: "😢 EMOTIONAL", pitch: 0.78, rate: baseRate * 0.84, vol: 0.88 }};
                if (/excit|hurry|quick|run|now!|god!|amazing|yes!/.test(low) || line.includes("!"))
                    return {{ label: "⚡ DRAMATIC", pitch: 1.16, rate: baseRate * 1.12, vol: 1.0 }};
                if (line.includes("?"))
                    return {{ label: "❓ INQUISITIVE", pitch: 1.10, rate: baseRate * 0.98, vol: 0.95 }};
                if (speaker === "NARRATOR" || speaker === "SCENE")
                    return {{ label: "🎬 SCENE ACTION", pitch: 0.94, rate: baseRate * 0.96, vol: 0.90 }};
                return {{ label: "🎙️ DIALOGUE", pitch: 1.02, rate: baseRate, vol: 0.98 }};
            }}

            function parseScript(text) {{
                const lines = text.split(/\\r?\\n/).map(l => l.trim()).filter(Boolean);
                const items = [];
                let speaker = "NARRATOR";
                let cue = "";
                for (const l of lines) {{
                    if (/^(INT\\.|EXT\\.|CUT TO|FADE)/.test(l.toUpperCase())) {{
                        speaker = "SCENE";
                        cue = "";
                        items.push({{ speaker: "SCENE", text: l.replace(/[-.]/g, " "), cue: "narrator" }});
                    }} else if (/^[A-Z][A-Z0-9 ._-]{{1,28}}$/.test(l) && !l.endsWith(".")) {{
                        speaker = l;
                        cue = "";
                    }} else if (/^\\(.*\\)$/.test(l)) {{
                        cue = l;
                    }} else {{
                        items.push({{ speaker: speaker, text: l, cue: cue }});
                        cue = "";
                    }}
                }}
                return items.length ? items : [{{ speaker: "NARRATOR", text: text, cue: "" }}];
            }}

            function speakNext(idx) {{
                if (isStopped || idx >= queue.length) {{
                    if (!isStopped) {{
                        badgeEl.textContent = "✅ COMPLETE";
                        statusEl.textContent = "Dramatic table read finished.";
                    }}
                    return;
                }}
                const item = queue[idx];
                const emo = detectEmotion(item.text, item.speaker, item.cue);
                const utter = new SpeechSynthesisUtterance(item.text);
                utter.lang = targetLang;
                utter.pitch = Math.min(2.0, Math.max(0.5, emo.pitch));
                utter.rate = Math.min(2.0, Math.max(0.5, emo.rate));
                utter.volume = emo.vol;

                const voices = window.speechSynthesis.getVoices();
                const langVoices = voices.filter(v => v.lang.toLowerCase().startsWith(targetLang.slice(0, 2).toLowerCase()));
                if (langVoices.length > 1 && item.speaker !== "NARRATOR" && item.speaker !== "SCENE") {{
                    const hash = item.speaker.split("").reduce((a, c) => a + c.charCodeAt(0), 0);
                    utter.voice = langVoices[hash % langVoices.length];
                }} else if (langVoices.length > 0) {{
                    utter.voice = langVoices[0];
                }}

                utter.onstart = () => {{
                    badgeEl.textContent = item.speaker + " · " + emo.label;
                    statusEl.textContent = "🗣️ " + item.text.slice(0, 90) + (item.text.length > 90 ? "..." : "");
                }};
                utter.onend = () => speakNext(idx + 1);
                utter.onerror = () => speakNext(idx + 1);
                window.speechSynthesis.speak(utter);
            }}

            document.getElementById("playBtn").onclick = () => {{
                if (!("speechSynthesis" in window)) {{
                    statusEl.textContent = "Speech synthesis not supported in this browser.";
                    return;
                }}
                window.speechSynthesis.cancel();
                isStopped = false;
                queue = parseScript(rawScript);
                speakNext(0);
            }};
            document.getElementById("pauseBtn").onclick = () => {{
                if (window.speechSynthesis.paused) {{
                    window.speechSynthesis.resume();
                    badgeEl.textContent = "▶️ RESUMED";
                }} else if (window.speechSynthesis.speaking) {{
                    window.speechSynthesis.pause();
                    badgeEl.textContent = "⏸️ PAUSED";
                }}
            }};
            document.getElementById("stopBtn").onclick = () => {{
                isStopped = true;
                window.speechSynthesis.cancel();
                badgeEl.textContent = "⏹️ STOPPED";
                statusEl.textContent = "Playback stopped.";
            }};
        </script>
        """
        components.html(html_code, height=118)
