"""Nocturne Atlas (@NocturneAtlasWorld) — 5000% Supreme-Quality $0 Sleep Documentary & Nocturnal Shorts Engine.

Upgrades:
- Strict 100% English guard (_is_spanish_leak) blocking any Spanish analyst note leak.
- Hypnotic 32-38s Shorts (78-96 words) with hook banner + Moonlight-Gold era badge + serif word-pop captions.
- Chapter-structured ~45 min Sleep Documentaries (23-26 min narration + 20 min ultra-dim Dark Screen tail).
- ZERO-LOOP unique HD dark nocturnal cinema clips (14 unique for Shorts, 32 unique for Longs) ranked by batched Gemini Vision.
- Stereo breathing night rain + 4Hz Binaural Theta (174/178Hz) with sidechain vocal ducking & exact 1.2s SRT sync.
- High-CTR auto-fit Moonlight-Gold serif thumbnails + US bedtime peak-hour premiere support.
"""

from __future__ import annotations

import asyncio
import io
import json
import logging
import os
import random
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

logger = logging.getLogger("NocturneAtlas.Engine")
ROOT = Path(__file__).resolve().parent

GOLD_RGB = (240, 208, 136)
MIDNIGHT_RGB = (4, 7, 16)

PILLAR_VIDEO_QUERIES = {
    "ancient_history": ["ancient ruins night", "candlelight dark library", "old stone architecture night", "ancient temple mist", "night stars desert"],
    "deep_space": ["nebula galaxy space dark", "milky way night stars", "planet cosmos dark", "moon night clouds", "aurora night sky"],
    "lost_civilizations": ["ancient temple jungle mist", "misty mountains twilight", "ancient stone ruins dark", "desert canyon night stars", "ocean waves moonlight"],
    "stoic_philosophy": ["candlelight dark study", "rain window night", "forest mist twilight", "ocean waves night moon", "fireplace dark cozy"],
}

_SPANISH_LEAK_RE = re.compile(
    r"(?:\b(?:el|la|los|las|para|con|por|del|una|unos|unas|como|cómo|qué|tu|tus|sus|"
    r"noche|historia|dormir|sueño|antigua|antiguo|silencio|lugar|civilización|paz)\b|[¿¡])",
    re.IGNORECASE,
)


def _is_spanish_leak(text: str) -> bool:
    s = f" {text or ''} "
    hits = _SPANISH_LEAK_RE.findall(s)
    return len(hits) >= 2 or any(ch in s for ch in ("¿", "¡", "ñ", "á", "é", "í", "ó", "ú"))


def _get_serif_font_path(bold: bool = True) -> Optional[str]:
    cands = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "C:/Windows/Fonts/georgiab.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", "C:/Windows/Fonts/georgia.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    return next((f for f in cands if Path(f).is_file()), None)


def _fit_serif_font(draw: ImageDraw.ImageDraw, text: str, max_width: int, start_size: int, min_size: int = 28, bold: bool = True) -> ImageFont.FreeTypeFont:
    fp = _get_serif_font_path(bold=bold)
    sz = start_size
    while sz >= min_size:
        f = ImageFont.truetype(fp, sz) if fp else ImageFont.load_default()
        bb = draw.textbbox((0, 0), text, font=f)
        if (bb[2] - bb[0]) <= max_width or not fp:
            return f
        sz -= 2
    return ImageFont.truetype(fp, min_size) if fp else ImageFont.load_default()


def _get_gemini_keys() -> List[str]:
    keys = [os.getenv(k, "").strip() for k in ("GEMINI_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3")]
    return [k for k in dict.fromkeys(keys) if k]


def _load_growth_directives() -> str:
    gb_p = ROOT / "brain" / "growth_brain.json"
    if not gb_p.is_file():
        return ""
    try:
        rec = json.loads(gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}
        if not rec:
            return ""
        return (
            "\nDAILY AUDIENCE INTELLIGENCE (NOTE: translate ideas into 100% NATIVE ENGLISH — NEVER output Spanish!):\n"
            f"- Winning title formulas: {rec.get('winning_title_formulas', [])}\n"
            f"- Topics to double down on: {rec.get('topics_to_double_down', [])}\n"
            f"- Thumbnail CTR guidelines: {rec.get('thumbnail_guidelines', [])}\n"
            f"- Angles to avoid: {rec.get('angles_to_avoid', [])}\n"
        )
    except Exception:
        return ""


def _call_gemini_json(prompt: str, temperature: float = 0.7) -> Dict[str, Any]:
    keys = _get_gemini_keys()
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY configured.")

    from google import genai
    from google.genai import types

    last_err: Optional[Exception] = None
    for round_idx in range(3):
        for model_id in ("gemini-flash-latest", "gemini-flash-lite-latest", "gemini-2.5-flash"):
            for key in keys:
                try:
                    client = genai.Client(api_key=key, http_options=types.HttpOptions(api_version="v1beta", timeout=45_000))
                    resp = client.models.generate_content(
                        model=model_id,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            temperature=temperature,
                            response_mime_type="application/json",
                            max_output_tokens=8192,
                        ),
                    )
                    txt = (getattr(resp, "text", "") or "").strip()
                    txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt, flags=re.I)
                    if txt:
                        return json.loads(txt)
                except Exception as exc:
                    last_err = exc
                    logger.warning("Gemini (%s, r%d) error: %s", model_id, round_idx + 1, str(exc)[:110])
                    if "404" in str(exc):
                        break
        if round_idx < 2:
            time.sleep(10 * (round_idx + 1))
    raise RuntimeError(f"Gemini JSON failed after retries: {last_err}")


def generate_sleep_documentary_script(topic: Dict[str, str]) -> Dict[str, Any]:
    gb = _load_growth_directives()
    prompt = f"""You are the lead writer for 'Nocturne Atlas' (@NocturneAtlasWorld), a prestigious English YouTube sleep documentary channel (style: Boring History for Sleep, Get Sleepy, A24 Calm).
CRITICAL LANGUAGE RULE: Output 100% native velvety English ONLY. NEVER write a single Spanish word.

Write a deeply soothing, atmospheric, historically/scientifically rich sleep documentary about:
TOPIC: "{topic['title']}"
PREMISE: "{topic['hook']}"
{gb}
STRICT SLEEP-WRITING RULES:
1. TONE: Whisper-soft, poetic, slow-paced, non-stimulating. NO exclamation marks (!), NO loud CTAs.
2. LENGTH: Exactly 6 rich, tranquil chapters. Each chapter MUST be 400 to 480 words of continuous, flowing prose (~2,500-2,850 words total = 23-26 min audio).
3. OPENING: Gently invite the listener to dim the lights and drift into the story.
4. CLOSING: Gradually grow softer and sleepier in Chapter 6, ending with a gentle goodnight whisper.
5. For EACH chapter provide:
   - "chapter_title": short calm title (max 34 chars, no leading "Chapter X:")
   - "era_label": brief UPPERCASE place/era stamp (e.g. "ALEXANDRIA · 250 BC", "DEEP SPACE · 4Hz")
   - "video_queries": 4 short dark nocturnal English stock-video queries matching that chapter
   - "narration": 400-480 words of tranquil prose.

Return ONLY valid JSON:
{{
  "youtube_title": "Compelling calm English sleep title (max 76 chars, e.g. 'Ancient Alexandria at Night | History to Fall Asleep To')",
  "thumbnail_headline": "SHORT 2-4 WORD GOLD TITLE (e.g. 'ALEXANDRIA AT NIGHT')",
  "description_intro": "2 calming English sentences describing this nocturnal journey.",
  "tags": ["15 high-RPM English sleep documentary SEO tags"],
  "video_queries": ["q1", "q2", "q3", "q4", "q5", "q6"],
  "chapters": [
    {{
      "chapter_title": "The Harbor at Dusk",
      "era_label": "ALEXANDRIA · 250 BC",
      "video_queries": ["ancient harbor night", "calm dark sea moon", "lantern stone wall", "stars night sky"],
      "narration": "400-480 words..."
    }}
  ]
}}"""
    for attempt in range(2):
        data = _call_gemini_json(prompt, temperature=0.70 if attempt == 0 else 0.45)
        if not data.get("chapters") or len(data["chapters"]) < 4:
            continue
        title = str(data.get("youtube_title") or "")
        sample = " ".join(str(c.get("narration") or "") for c in data["chapters"][:2])
        if _is_spanish_leak(title) or _is_spanish_leak(sample):
            logger.warning("Spanish leak detected in sleep doc (attempt %d), retrying...", attempt + 1)
            continue
        return data
    raise RuntimeError("Gemini failed to generate a valid 100% English sleep documentary.")


def generate_sleep_short_script(topic: Dict[str, str]) -> Dict[str, Any]:
    gb = _load_growth_directives()
    prompt = f"""You are the lead writer for 'Nocturne Atlas' (@NocturneAtlasWorld — Ancient History, Deep Space & Forgotten Worlds for Sleep).
CRITICAL LANGUAGE RULE: Output 100% native velvety English ONLY. NEVER write a single Spanish word.

Create a deeply hypnotic, high-retention 32-to-38-second vertical YouTube Short (9:16) inspired by:
TOPIC: "{topic['title']}"
PREMISE: "{topic['hook']}"
{gb}
VIRAL NOCTURNAL SHORT RULES (STRICT):
1. 1.5s SENSORY IMMERSION HOOK: First sentence 8-12 words MAX pulling the viewer straight into a quiet night scene (e.g. "What did a Viking longhouse sound like at two in the morning?"). NO exclamation marks, NO "Did you know".
2. LENGTH: EXACTLY 78 to 96 words in English (32-38 seconds spoken — ultra-hypnotic, zero filler, optimal for 95%+ retention!).
3. SOFT LOOP ENDING: End gently so the final line drifts seamlessly back into the opening.
4. VISUAL HUD:
   - "hook_banner": 3 to 5 UPPERCASE atmospheric words (e.g. "VIKING LONGHOUSE AT 2 AM")
   - "era_badge": short place + era stamp (e.g. "NORWAY · 940 AD", "ATHENS · 430 BC", "DEEP SPACE · 4Hz")
5. VISUAL QUERIES: 7 short 2-3 word dark nocturnal vertical English Pexels queries.

Return ONLY valid JSON:
{{
  "youtube_title": "Hypnotic English Short title (max 56 chars) #SleepStories #Shorts",
  "hook_banner": "3 TO 5 UPPERCASE WORDS",
  "era_badge": "PLACE · YEAR",
  "description_intro": "1-2 peaceful English sentences.",
  "tags": ["10 English sleep/history/space SEO tags"],
  "narration": "78-96 words of tranquil continuous English prose...",
  "video_queries": ["q1", "q2", "q3", "q4", "q5", "q6", "q7"]
}}"""
    for attempt in range(2):
        data = _call_gemini_json(prompt, temperature=0.72 if attempt == 0 else 0.45)
        title = str(data.get("youtube_title") or "")
        narr = str(data.get("narration") or "")
        if not narr:
            continue
        if _is_spanish_leak(title) or _is_spanish_leak(narr):
            logger.warning("Spanish leak detected in nocturnal Short (attempt %d), retrying...", attempt + 1)
            continue
        return data
    raise RuntimeError("Gemini failed to generate a valid 100% English nocturnal Short.")


def _sanitize_for_sleep_tts(text: str) -> str:
    txt = re.sub(r"\[[^\]]*\]", " ", text)
    txt = txt.replace("!", ".").replace("*", "").replace("#", "")
    return re.sub(r"\s+", " ", txt).strip()


async def _edge_tts_chunk(text: str, out_mp3: Path, voice: str, rate: str, pitch: str) -> None:
    import edge_tts
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await asyncio.wait_for(comm.save(str(out_mp3)), timeout=180)


def synthesize_sleep_voice(text: str, out_mp3: Path, is_short: bool = False) -> Path:
    clean = _sanitize_for_sleep_tts(text)
    voice = "en-GB-RyanNeural" if not is_short else "en-US-AndrewMultilingualNeural"
    rate = "-16%" if not is_short else "-9%"
    pitch = "-5Hz" if not is_short else "-3Hz"

    sentences = re.split(r"(?<=[.!?])\s+", clean)
    chunks: List[str] = []
    buf = ""
    for s in sentences:
        if len(buf) + len(s) + 1 > 2100 and buf:
            chunks.append(buf.strip())
            buf = s
        else:
            buf = f"{buf} {s}".strip()
    if buf:
        chunks.append(buf.strip())

    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    part_files: List[Path] = []
    for idx, chunk in enumerate(chunks, 1):
        p = out_mp3.parent / f"_tts_part_{idx:02d}.mp3"
        ok = False
        for attempt in range(3):
            try:
                v_use = voice if attempt == 0 else ("en-US-ChristopherNeural" if attempt == 1 else "en-GB-ThomasNeural")
                asyncio.run(_edge_tts_chunk(chunk, p, v_use, rate, pitch))
                if p.is_file() and p.stat().st_size > 2000:
                    ok = True
                    break
            except Exception as exc:
                logger.warning("Edge-TTS chunk %d attempt %d failed: %s", idx, attempt + 1, exc)
                time.sleep(2)
        if not ok:
            raise RuntimeError(f"Edge-TTS failed on chunk {idx}")
        part_files.append(p)

    if len(part_files) == 1:
        part_files[0].replace(out_mp3)
    else:
        concat_txt = out_mp3.parent / "_tts_concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in part_files), encoding="utf-8")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(out_mp3)],
            check=True,
        )
        for p in part_files:
            p.unlink(missing_ok=True)
        concat_txt.unlink(missing_ok=True)
    return out_mp3


def _probe_duration(media_path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(media_path)],
        text=True,
    ).strip()
    return float(out or 0.0)


def mix_sleep_audio_master(voice_mp3: Path, out_m4a: Path, tail_ambient_sec: int = 1200, is_short: bool = False) -> Tuple[Path, float, float]:
    """Velvety sleep voice + sidechain-ducked stereo breathing rain + 4Hz Binaural Theta (174Hz L / 178Hz R).
    NOTE: tremolo frequency strictly >= 0.12 (FFmpeg requires >= 0.1)."""
    v_dur = _probe_duration(voice_mp3)
    total_dur = v_dur + (1.2 if is_short else tail_ambient_sec)
    delay_ms = 100 if is_short else 1200
    fade_in = 0.5 if is_short else 3.5
    fade_out = 1.2 if is_short else 12.0
    fade_start = max(1.0, total_dur - fade_out)
    target_lufs = -14 if is_short else -16

    filter_complex = (
        f"[0:a]aresample=44100,adelay={delay_ms}|{delay_ms},volume=1.0,"
        f"equalizer=f=170:t=q:w=1.2:g=3.0,equalizer=f=4800:t=q:w=1.5:g=-2.8,aecho=0.8:0.88:35:0.12,"
        f"asplit=2[v][sc];"
        f"anoisesrc=d={total_dur:.2f}:c=brown:r=44100:a=0.055,lowpass=f=460,highpass=f=45,"
        f"tremolo=f=0.12:d=0.22,afade=t=in:st=0:d={fade_in},afade=t=out:st={fade_start:.2f}:d={fade_out}[rain];"
        f"sine=frequency=174:sample_rate=44100:duration={total_dur:.2f},volume=0.011,lowpass=f=260[tl];"
        f"sine=frequency=178:sample_rate=44100:duration={total_dur:.2f},volume=0.011,lowpass=f=260[tr];"
        f"[tl][tr]amerge=inputs=2,afade=t=in:st=0:d={fade_in},afade=t=out:st={fade_start:.2f}:d={fade_out}[theta];"
        f"[rain][theta]amix=inputs=2:normalize=0[amb_raw];"
        f"[amb_raw][sc]sidechaincompress=threshold=0.03:ratio=2.6:attack=35:release=520:makeup=1.0[amb_duck];"
        f"[v][amb_duck]amix=inputs=2:duration=longest:dropout_transition=3:normalize=0,"
        f"loudnorm=I={target_lufs}:TP=-1.5:LRA=9[aout]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(voice_mp3),
            "-filter_complex", filter_complex,
            "-map", "[aout]",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{total_dur:.2f}",
            str(out_m4a),
        ],
        check=True,
    )
    return out_m4a, total_dur, v_dur


def _ass_ts(sec: float) -> str:
    sec = max(0.0, sec)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        sec += 1
        cs = 0
    s = int(sec)
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _esc_ass(s: str) -> str:
    return (s or "").replace("\\", "").replace("{", "(").replace("}", ")")


def build_nocturne_short_ass(
    text: str,
    voice_dur: float,
    out_ass: Path,
    hook_banner: str = "",
    era_badge: str = "",
) -> Path:
    """Pro 1080x1920 centered Moonlight-Gold (#F0D088) hook banner + era badge + serif word-pop captions."""
    words = _sanitize_for_sleep_tts(text).split()
    if not words:
        return out_ass

    groups: List[List[str]] = []
    i = 0
    while i < len(words):
        chunk = words[i : i + 3]
        if len(chunk) == 3 and sum(len(w) for w in chunk) > 20:
            chunk = words[i : i + 2]
        groups.append(chunk)
        i += len(chunk)

    def _w_weight(w: str) -> float:
        return max(2.5, len(w) + (5.5 if w.endswith((".", "!", "?")) else 0.0) + (2.5 if w.endswith((",", ";", "—")) else 0.0))

    total_w = float(sum(_w_weight(w) for g in groups for w in g)) or 1.0
    usable = max(3.0, voice_dur - 0.14)

    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        # Moonlight Gold #F0D088 -> ASS BGR &H0088D0F0
        "Style: MoonCap,DejaVu Serif,64,&H00F2F6FA,&H00F2F6FA,&H00080D1A,&H90000000,-1,0,0,0,100,100,1.2,0,1,4.5,3,5,70,70,0,1\n"
        "Style: MoonHook,DejaVu Serif,50,&H0088D0F0,&H0088D0F0,&H00060A16,&HC8060A16,-1,0,0,0,100,100,2.2,0,3,12,0,8,60,60,340,1\n"
        "Style: EraPill,DejaVu Sans,34,&H0088D0F0,&H0088D0F0,&H00060A16,&HC0060A16,-1,0,0,0,100,100,3.2,0,3,9,0,8,60,60,345,1\n"
        "Style: BrandTag,DejaVu Sans,26,&H00C8D6E8,&H00C8D6E8,&H00060A16,&H80000000,-1,0,0,0,100,100,4.2,0,1,2.2,1,8,60,60,268,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    events: List[str] = [f"Dialogue: 1,0:00:00.00,{_ass_ts(voice_dur + 1.1)},BrandTag,,0,0,0,,NOCTURNE ATLAS"]
    clean_banner = _esc_ass((hook_banner or "").upper().strip()[:32])
    clean_era = _esc_ass((era_badge or "").upper().strip()[:28])
    if clean_banner:
        events.append(f"Dialogue: 2,0:00:00.00,0:00:02.50,MoonHook,,0,0,0,,{{\\fad(140,300)}}{clean_banner}")
    if clean_era:
        st_era = "0:00:02.50" if clean_banner else "0:00:00.00"
        events.append(f"Dialogue: 2,{st_era},{_ass_ts(voice_dur + 0.9)},EraPill,,0,0,0,,{{\\fad(200,350)}}{clean_era}")

    cur = 0.08
    for g in groups:
        g_durs = [usable * (_w_weight(w) / total_w) for w in g]
        for active_idx, w_dur in enumerate(g_durs):
            st = cur
            en = cur + max(0.16, w_dur)
            rendered = []
            for j, w in enumerate(g):
                uw = _esc_ass(w)
                if j == active_idx:
                    rendered.append(f"{{\\c&H0088D0F0&\\fscx106\\fscy106}}{uw}{{\\c&H00F2F6FA&\\fscx100\\fscy100}}")
                else:
                    rendered.append(uw)
            events.append(f"Dialogue: 3,{_ass_ts(st)},{_ass_ts(en)},MoonCap,,0,0,0,,{' '.join(rendered)}")
            cur = en

    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out_ass


def build_synced_sleep_srt(text: str, voice_dur: float, out_srt: Path, words_per_line: int = 8) -> Path:
    """Character-weighted synced SRT subtitles aligned strictly to adelay=1200ms."""
    clean = _sanitize_for_sleep_tts(text)
    words = clean.split()
    lines = [" ".join(words[i : i + words_per_line]) for i in range(0, len(words), words_per_line)]
    if not lines:
        return out_srt

    weights = [max(6, len(ln) + ln.count(".") * 7 + ln.count(",") * 3) for ln in lines]
    total_w = float(sum(weights))
    usable = max(3.0, voice_dur - 0.5)

    def _ts(sec: float) -> str:
        sec = max(0.0, sec)
        ms = int(round((sec - int(sec)) * 1000))
        if ms >= 1000:
            sec += 1
            ms = 0
        s = int(sec)
        h, s = divmod(s, 3600)
        m, s = divmod(s, 60)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    cur = 1.2  # Exact match to 1200ms adelay in mix_sleep_audio_master
    blocks = []
    for i, (ln, w) in enumerate(zip(lines, weights), 1):
        dt = usable * (w / total_w)
        blocks.append(f"{i}\n{_ts(cur)} --> {_ts(cur + max(0.6, dt - 0.06))}\n{ln}\n")
        cur += dt
    out_srt.write_text("\n".join(blocks), encoding="utf-8")
    return out_srt


def _vision_rank_nocturne_pexels(vids: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
    """Rank up to 4 Pexels thumbnails in 1 batched Gemini Vision call — favors dark nocturnal mood, rejects daylight/tourists."""
    if len(vids) <= 2:
        return vids
    keys = _get_gemini_keys()
    if not keys:
        return vids

    pool = vids[:4]
    imgs: List[Any] = []
    mapped: List[Dict[str, Any]] = []
    for v in pool:
        turl = str(v.get("image") or "").strip()
        if not turl:
            continue
        try:
            r = requests.get(turl, timeout=7)
            if r.status_code == 200 and len(r.content) > 1500:
                im = Image.open(io.BytesIO(r.content)).convert("RGB")
                im.thumbnail((448, 448))
                imgs.append(im)
                mapped.append(v)
        except Exception:
            continue

    if len(mapped) < 2:
        return vids

    prompt = (
        f"You are a film editor for 'Nocturne Atlas', an ultra-calm NIGHTTIME sleep documentary channel. "
        f"Query: '{query}'. Attached are video thumbnails 1..{len(mapped)}. "
        "Order indices from BEST to WORST for a serene dark sleep atmosphere (strongly prefer night, candlelight, mist, stars, moonlight, calm architecture; "
        "push down bright sunny daytime tourists, crowds, cars, office scenes, or text overlays).\n"
        'Return ONLY JSON: {"order": [1, 2, 3]}'
    )
    try:
        from google import genai
        from google.genai import types
        for vk in keys[:2]:
            try:
                cli = genai.Client(api_key=vk, http_options=types.HttpOptions(api_version="v1beta", timeout=20_000))
                resp = cli.models.generate_content(
                    model="gemini-flash-lite-latest",
                    contents=[prompt, *imgs],
                    config=types.GenerateContentConfig(temperature=0.1, response_mime_type="application/json"),
                )
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", (getattr(resp, "text", "") or "").strip(), flags=re.I)
                order = json.loads(raw).get("order") or []
                ranked = [mapped[i - 1] for i in order if isinstance(i, int) and 1 <= i <= len(mapped)]
                if ranked:
                    used_ids = {v.get("id") for v in ranked}
                    return ranked + [v for v in vids if v.get("id") not in used_ids]
            except Exception:
                continue
    finally:
        for im in imgs:
            try:
                im.close()
            except Exception:
                pass
    return vids


def fetch_nocturne_cinema_clips(
    queries: List[str],
    pillar: str,
    out_dir: Path,
    width: int,
    height: int,
    count: int = 14,
) -> List[Path]:
    """Fetch strictly UNIQUE, Vision-ranked dark nocturnal HD clips from Pexels."""
    pexels_key = os.getenv("PEXELS_API_KEY", "").strip()
    if not pexels_key:
        raise RuntimeError("PEXELS_API_KEY required for Nocturne Atlas real cinema clips.")

    orient = "landscape" if width >= height else "portrait"
    all_q = list(dict.fromkeys(
        [q.strip() for q in (queries or []) if str(q).strip()]
        + PILLAR_VIDEO_QUERIES.get(pillar, PILLAR_VIDEO_QUERIES["deep_space"])
        + ["night stars sky", "candlelight dark room", "misty forest night", "ocean waves moonlight", "rain night window"]
    ))
    out_dir.mkdir(parents=True, exist_ok=True)
    clips: List[Path] = []
    seen = set()

    for q in all_q:
        if len(clips) >= count:
            break
        try:
            r = requests.get(
                "https://api.pexels.com/videos/search",
                headers={"Authorization": pexels_key},
                params={"query": q, "orientation": orient, "per_page": 10, "size": "medium"},
                timeout=20,
            )
            if r.status_code != 200:
                continue
            vids = [v for v in (r.json().get("videos") or []) if v.get("id") not in seen and int(v.get("duration", 0)) >= 4]
            if not vids:
                continue
            ranked = _vision_rank_nocturne_pexels(vids, q)
            per_q_limit = 2 if count <= 16 else 3
            taken = 0
            for v in ranked:
                if len(clips) >= count or taken >= per_q_limit:
                    break
                vid_id = v.get("id")
                if vid_id in seen:
                    continue
                files = [f for f in (v.get("video_files") or []) if f.get("file_type") == "video/mp4" and 720 <= int(f.get("width", 0)) <= 1920]
                if not files:
                    files = [f for f in (v.get("video_files") or []) if f.get("file_type") == "video/mp4"]
                if not files:
                    continue
                files.sort(key=lambda x: abs(int(x.get("width", 0)) - width))
                dl_url = files[0].get("link")
                if not dl_url:
                    continue
                dst = out_dir / f"noct_{len(clips)+1:02d}_{vid_id}.mp4"
                with requests.get(dl_url, stream=True, timeout=45) as dr:
                    dr.raise_for_status()
                    with open(dst, "wb") as fp:
                        shutil.copyfileobj(dr.raw, fp)
                if dst.stat().st_size > 150_000:
                    seen.add(vid_id)
                    clips.append(dst)
                    taken += 1
                    logger.info("Nocturne HD unique clip %d/%d ready (%s | q='%s')", len(clips), count, dst.name, q)
        except Exception as exc:
            logger.warning("Pexels clip query '%s' error: %s", q, str(exc)[:80])
    return clips


def _render_sleep_chapter_card_png(ch_num: int, title: str, era_label: str, out_png: Path, width: int = 1920, height: int = 1080) -> Path:
    im = Image.new("RGB", (width, height), MIDNIGHT_RGB)
    d = ImageDraw.Draw(im)
    d.rectangle([58, 58, width - 58, height - 58], outline=(68, 62, 46), width=2)
    cy = height // 2

    fp_b = _get_serif_font_path(bold=True)
    fp_r = _get_serif_font_path(bold=False)
    f_k = ImageFont.truetype(fp_b, 28) if fp_b else ImageFont.load_default()
    f_f = ImageFont.truetype(fp_r, 24) if fp_r else ImageFont.load_default()

    kt = f"CHAPTER {ch_num}"
    kb = d.textbbox((0, 0), kt, font=f_k)
    d.text(((width - (kb[2] - kb[0])) // 2, cy - 118), kt, font=f_k, fill=GOLD_RGB)

    tt = (title or f"Part {ch_num}").upper()
    f_t = _fit_serif_font(d, tt, width - 220, 68, min_size=36, bold=True)
    tb = d.textbbox((0, 0), tt, font=f_t)
    d.text(((width - (tb[2] - tb[0])) // 2, cy - 42), tt, font=f_t, fill=(244, 240, 228))

    d.line([(width // 2 - 120, cy + 54), (width // 2 + 120, cy + 54)], fill=GOLD_RGB, width=2)
    foot = (era_label or "NOCTURNE ATLAS").upper()[:32]
    fb = d.textbbox((0, 0), foot, font=f_f)
    d.text(((width - (fb[2] - fb[0])) // 2, cy + 82), foot, font=f_f, fill=(170, 162, 144))

    im.save(out_png, format="PNG")
    return out_png


def _render_dark_screen_card_png(out_png: Path, width: int = 1920, height: int = 1080) -> Path:
    """Ultra-dim (<6% luminance) sleeping screen card with whisper-soft starlight label."""
    im = Image.new("RGB", (width, height), (2, 4, 9))
    d = ImageDraw.Draw(im)
    fp = _get_serif_font_path(bold=False)
    f = ImageFont.truetype(fp, 24) if fp else ImageFont.load_default()
    txt = "DARK SCREEN  ·  SLEEP MODE  ·  4Hz THETA RAIN"
    bb = d.textbbox((0, 0), txt, font=f)
    d.text(((width - (bb[2] - bb[0])) // 2, height - 96), txt, font=f, fill=(28, 34, 48))
    im.save(out_png, format="PNG")
    return out_png


def render_sleep_cinema_video(
    clips: List[Path],
    audio_m4a: Path,
    total_dur: float,
    out_mp4: Path,
    srt_path: Path,
    width: int = 1920,
    height: int = 1080,
    voice_dur: float = 0.0,
    chapters: Optional[List[Dict[str, Any]]] = None,
) -> Tuple[Path, Path]:
    """ZERO-LOOP nocturnal renderer:
    - Shorts: every unique clip plays ONCE (no loop), smooth soft fades, Moonlight-Gold ASS captions.
    - Longs: 6 serene Chapter Cards across 32 unique slow-motion clips, fading gently into 20-min ultra-dim Dark Screen tail."""
    if not clips:
        raise RuntimeError("No real HD cinema clips available for Nocturne Atlas.")

    work = out_mp4.parent / "_cinema"
    work.mkdir(parents=True, exist_ok=True)
    is_short = height > width
    fps = 30 if is_short else 24
    fd = 0.28 if is_short else 1.0
    pts_vf = "" if is_short else "setpts=1.25*PTS,"

    ch_list = (chapters or []) if not is_short else []
    narr_cut = (voice_dur + 8.0) if (not is_short and voice_dur > 60.0 and total_dur > voice_dur + 120.0) else 0.0
    active_dur = narr_cut if narr_cut > 0.0 else total_dur

    card_dur = 3.2 if ch_list else 0.0
    body_dur = max(float(len(clips)) * 2.2, active_dur - len(ch_list) * card_dur)
    clip_dur = max(2.2 if is_short else 10.0, body_dur / len(clips))

    ch_insert: Dict[int, Tuple[int, Dict[str, Any]]] = {}
    if ch_list:
        step = max(1, len(clips) // len(ch_list))
        for ci, ch in enumerate(ch_list):
            ch_insert[min(len(clips) - 1, ci * step)] = (ci + 1, ch)

    norm_clips: List[Path] = []
    for idx, src in enumerate(clips):
        if idx in ch_insert:
            cnum, ch = ch_insert[idx]
            cp = _render_sleep_chapter_card_png(cnum, ch.get("chapter_title", ""), ch.get("era_label", ""), work / f"ch_{cnum:02d}.png", width, height)
            cm = work / f"ch_{cnum:02d}.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(cp),
                    "-vf", f"scale={width}:{height},fps={fps},fade=t=in:st=0:d=0.6,fade=t=out:st={card_dur - 0.6:.2f}:d=0.6,format=yuv420p",
                    "-t", f"{card_dur:.2f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-an", str(cm),
                ],
                check=True,
            )
            norm_clips.append(cm)

        dst = work / f"seg_{idx:02d}.mp4"
        vf = (
            f"{pts_vf}scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
            f"fps={fps},eq=brightness=-0.10:contrast=1.10:saturation=0.84,vignette=PI/4.5,"
            f"fade=t=in:st=0:d={fd:.2f},fade=t=out:st={max(0.2, clip_dur - fd):.2f}:d={fd:.2f},format=yuv420p"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-stream_loop", "-1", "-i", str(src),
                "-t", f"{clip_dur:.2f}",
                "-vf", vf,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-an",
                str(dst),
            ],
            check=True,
        )
        norm_clips.append(dst)

    thumb_bg = work / "thumb_bg.jpg"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.2", "-i", str(clips[0]), "-vframes", "1", "-q:v", "2", str(thumb_bg)],
        check=True,
    )

    concat_txt = work / "reel.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in norm_clips), encoding="utf-8")
    reel_mp4 = work / "reel_base.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(reel_mp4)],
        check=True,
    )

    sub_esc = srt_path.resolve().as_posix().replace(":", r"\:")
    if srt_path.suffix.lower() == ".ass":
        vf_sub = f"ass='{sub_esc}'"
    else:
        fsize = 18 if width >= height else 16
        margin_v = 48 if width >= height else 68
        style = (
            f"FontName=DejaVu Serif,FontSize={fsize},PrimaryColour=&H00A8D0E8,"
            f"OutlineColour=&H40060A14,BorderStyle=1,Outline=1.5,Shadow=1,Alignment=2,MarginV={margin_v}"
        )
        vf_sub = f"subtitles='{sub_esc}':force_style='{style}'"

    if narr_cut > 0.0:
        part1_mp4 = work / "part1_narrated.mp4"
        dark_png = _render_dark_screen_card_png(work / "dark_card.png", width, height)
        dark_unit_mp4 = work / "dark_unit.mp4"
        part2_mp4 = work / "part2_dark_tail.mp4"
        tail_dur = max(30.0, total_dur - narr_cut)

        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(reel_mp4),
                "-t", f"{narr_cut:.2f}",
                "-vf", f"{vf_sub},tpad=stop_mode=clone:stop_duration=4,fade=t=out:st={max(1.0, narr_cut - 6.0):.2f}:d=6.0",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23", "-pix_fmt", "yuv420p", "-an",
                str(part1_mp4),
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(dark_png),
                "-t", "10", "-vf", f"scale={width}:{height},fps={fps},format=yuv420p",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28", "-an",
                str(dark_unit_mp4),
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-stream_loop", "-1", "-i", str(dark_unit_mp4),
                "-t", f"{tail_dur:.2f}", "-c:v", "copy", "-an", str(part2_mp4),
            ],
            check=True,
        )
        full_v_txt = work / "full_v.txt"
        full_v_txt.write_text(f"file '{part1_mp4.resolve().as_posix()}'\nfile '{part2_mp4.resolve().as_posix()}'\n", encoding="utf-8")
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-f", "concat", "-safe", "0", "-i", str(full_v_txt),
                "-i", str(audio_m4a),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "copy", "-shortest", "-t", f"{total_dur:.2f}", "-movflags", "+faststart",
                str(out_mp4),
            ],
            check=True,
        )
        for p in (part1_mp4, dark_unit_mp4, part2_mp4):
            p.unlink(missing_ok=True)
    else:
        # NO -stream_loop on reel_base.mp4: every unique Short clip plays ONCE!
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(reel_mp4),
                "-i", str(audio_m4a),
                "-map", "0:v:0", "-map", "1:a:0",
                "-vf", f"{vf_sub},tpad=stop_mode=clone:stop_duration=3",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "copy", "-t", f"{total_dur:.2f}", "-movflags", "+faststart",
                str(out_mp4),
            ],
            check=True,
        )
    for p in norm_clips + [reel_mp4]:
        p.unlink(missing_ok=True)
    return out_mp4, thumb_bg


def generate_sleep_thumbnail(bg_jpg: Path, headline: str, out_jpg: Path, duration_min: int = 45) -> Path:
    """High-CTR 1280x720 Moonlight-Gold serif thumbnail with auto-fit stacked headline."""
    im = Image.open(bg_jpg).convert("RGB").resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(0.74)
    im = ImageEnhance.Contrast(im).enhance(1.18)

    overlay = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(720):
        alpha = int(205 * ((y / 720) ** 1.45))
        od.line([(0, y), (1280, y)], fill=(4, 7, 16, alpha))
    im = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(im)

    fp_b = _get_serif_font_path(bold=True)
    f_badge = ImageFont.truetype(fp_b, 26) if fp_b else ImageFont.load_default()
    badge_txt = f"{duration_min} MIN  ·  DARK SCREEN  ·  4Hz THETA"
    bw = draw.textbbox((0, 0), badge_txt, font=f_badge)[2]
    bx = (1280 - bw) // 2
    draw.rounded_rectangle([bx - 24, 44, bx + bw + 24, 94], radius=22, fill=(8, 12, 26), outline=GOLD_RGB, width=2)
    draw.text((bx, 54), badge_txt, font=f_badge, fill=GOLD_RGB)

    words = (headline or "NIGHT IN HISTORY").upper().strip().split()
    if len(words) <= 2:
        line1, line2 = " ".join(words), ""
    else:
        split = max(1, len(words) // 2)
        line1, line2 = " ".join(words[:split]), " ".join(words[split:])

    if line2:
        f1 = _fit_serif_font(draw, line1, 1140, 82, min_size=40, bold=True)
        f2 = _fit_serif_font(draw, line2, 1140, 88, min_size=40, bold=True)
        w1 = draw.textbbox((0, 0), line1, font=f1)[2]
        w2 = draw.textbbox((0, 0), line2, font=f2)[2]
        x1, x2 = (1280 - w1) // 2, (1280 - w2) // 2
        draw.text((x1 + 4, 474), line1, font=f1, fill=(0, 0, 0))
        draw.text((x1, 470), line1, font=f1, fill=(246, 242, 232))
        draw.text((x2 + 4, 574), line2, font=f2, fill=(0, 0, 0))
        draw.text((x2, 570), line2, font=f2, fill=GOLD_RGB)
    else:
        f1 = _fit_serif_font(draw, line1, 1140, 96, min_size=44, bold=True)
        w1 = draw.textbbox((0, 0), line1, font=f1)[2]
        x1 = (1280 - w1) // 2
        draw.text((x1 + 4, 544), line1, font=f1, fill=(0, 0, 0))
        draw.text((x1, 540), line1, font=f1, fill=GOLD_RGB)

    im.save(out_jpg, quality=95)
    return out_jpg
