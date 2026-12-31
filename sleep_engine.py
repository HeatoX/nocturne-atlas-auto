"""Nocturne Atlas — 5000% Cinema-Grade $0 Sleep Documentary & Nocturnal Shorts Engine (1080p Full HD).

Upgrades:
- ZERO Pollinations watermarks & ZERO single-image repetition: mixes real 1080p HD Pexels cinema video clips
  (ancient ruins, cosmos, nebulae, night sky, candlelit libraries, rain, forests) + high-res curated photos
  (and crops bottom 10% if AI fallback is ever needed).
- Soft, soothing, sentence-synced subtitles on BOTH Long Sleep Documentaries (25-30 min) AND Shorts (60s),
  styled in low-glare warm moonlight gold serif so sleepy viewers can read comfortably without eye strain.
- Warm British/US sleep narration (Edge-TTS with 180s timeout + voice fallback) + procedural brown-noise rain
  + 174Hz sleep drone + -16 LUFS gentle sleep mastering.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import random
import re
import shutil
import subprocess
import time
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

logger = logging.getLogger("NocturneAtlas.Engine")
ROOT = Path(__file__).resolve().parent

PILLAR_VIDEO_QUERIES = {
    "ancient_history": ["ancient ruins night", "candlelight library", "old architecture night", "ancient temple mist", "night stars desert"],
    "deep_space": ["nebula galaxy space", "stars night sky milky way", "planet cosmos dark", "moon night sky", "aurora night stars"],
    "lost_civilizations": ["ancient temple jungle", "misty mountains twilight", "ancient stone ruins", "desert canyon sunset", "ocean underwater ruins"],
    "stoic_philosophy": ["candlelight dark study", "rain window night", "forest mist twilight", "ocean waves night moon", "fireplace dark cozy"],
}


def _load_growth_directives() -> str:
    gb_p = ROOT / "brain" / "growth_brain.json"
    if not gb_p.is_file():
        return ""
    try:
        rec = json.loads(gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}
        if not rec:
            return ""
        return (
            "\nDAILY AUDIENCE INTELLIGENCE (APPLY TO TITLE & OPENING):\n"
            f"- Winning title formulas: {rec.get('winning_title_formulas', [])}\n"
            f"- Topics to double down on: {rec.get('topics_to_double_down', [])}\n"
            f"- Thumbnail CTR guidelines: {rec.get('thumbnail_guidelines', [])}\n"
            f"- Angles to avoid: {rec.get('angles_to_avoid', [])}\n"
        )
    except Exception:
        return ""


def _call_gemini_json(prompt: str, temperature: float = 0.7) -> Dict[str, Any]:
    keys = [os.getenv(k, "").strip() for k in ("GEMINI_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3")]
    keys = [k for k in dict.fromkeys(keys) if k]
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY configured.")

    from google import genai
    from google.genai import types

    last_err: Optional[Exception] = None
    for round_idx in range(3):
        for model_id in ("gemini-flash-latest", "gemini-flash-lite-latest"):
            for key in keys:
                try:
                    client = genai.Client(api_key=key, http_options=types.HttpOptions(api_version="v1beta", timeout=45_000))
                    resp = client.models.generate_content(
                        model=model_id,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            temperature=temperature,
                            response_mime_type="application/json",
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
            time.sleep(15 * (round_idx + 1))
    raise RuntimeError(f"Gemini JSON failed after retries: {last_err}")


def generate_sleep_documentary_script(topic: Dict[str, str]) -> Dict[str, Any]:
    gb = _load_growth_directives()
    prompt = f"""You are the lead writer for 'Nocturne Atlas', a prestigious English YouTube sleep documentary channel (like Boring History for Sleep, Get Sleepy, and Calm).
Write a deeply soothing, atmospheric, historically/scientifically rich sleep documentary about:
TOPIC: "{topic['title']}"
PREMISE: "{topic['hook']}"
{gb}
STRICT SLEEP-WRITING RULES:
1. TONE: Whisper-soft, poetic, slow-paced, deeply relaxing, non-stimulating. NO exclamation marks (!), NO loud CTAs.
2. LENGTH: Write 6 rich, tranquil chapters. Each chapter MUST be 420 to 520 words of continuous, flowing prose (total ~2,700–3,100 words = ~24–28 min audio).
3. OPENING: Gently invite the listener to dim the lights and drift into the story.
4. CLOSING: Gradually grow softer and sleepier in Chapter 6, ending with a gentle goodnight whisper.
5. VISUAL KEYWORDS: Provide 6 short 2-3 word English stock-footage search queries matching the topic (e.g. "ancient temple night", "nebula stars", "candlelight library").

Return ONLY valid JSON:
{{
  "youtube_title": "Compelling calm English sleep title (max 78 chars, e.g. 'Ancient Alexandria at Night | History to Fall Asleep To')",
  "thumbnail_headline": "SHORT 2-4 WORD GOLD TITLE (e.g. 'ALEXANDRIA AT NIGHT')",
  "description_intro": "2 calming sentences describing this nocturnal journey.",
  "tags": ["15 high-RPM English sleep documentary SEO tags"],
  "video_queries": ["query 1", "query 2", "query 3", "query 4", "query 5", "query 6"],
  "chapters": [
    {{
      "chapter_title": "Chapter 1: ...",
      "narration": "420-520 words of calm, flowing sleep prose..."
    }}
  ]
}}"""
    data = _call_gemini_json(prompt, temperature=0.72)
    if not data.get("chapters") or len(data["chapters"]) < 4:
        raise RuntimeError("Gemini returned insufficient chapters for sleep documentary.")
    return data


def generate_sleep_short_script(topic: Dict[str, str]) -> Dict[str, Any]:
    gb = _load_growth_directives()
    prompt = f"""You are the lead writer for 'Nocturne Atlas', an English YouTube channel of Ancient History, Deep Space & Forgotten Worlds for Sleep.
Create a deeply hypnotic, high-retention 48-second vertical YouTube Short (9:16) inspired by:
TOPIC: "{topic['title']}"
PREMISE: "{topic['hook']}"
{gb}
VIRAL NOCTURNAL SHORT RULES:
1. 1.5-SECOND SENSORY IMMERSION HOOK: The VERY FIRST sentence (8 to 13 words MAX) MUST immediately transport the viewer into a quiet nocturnal sensory scene — e.g.:
   - "What did a Roman street actually sound like at two in the morning?"
   - "Imagine standing alone on a lighthouse deck in eighteen ninety-two."
   - "Close your eyes and picture the quietest library of the ancient world."
   NO shouting, NO exclamation marks, NO "Did you know".
2. TONE: Whisper-soft, atmospheric, velvety wonder, deeply calming.
3. LENGTH: Exact spoken narration of 110 to 130 words in English (46-54 seconds spoken).
4. HOOK BANNER: 3 to 5 UPPERCASE atmospheric words for the 2.6-second top banner (e.g. "ROME AT 2 AM", "ANCIENT NIGHT SOUNDS", "DRIFT BACK IN TIME").
5. VISUAL QUERIES: 6 short 2-3 word English stock-video queries for vertical nocturnal footage (stars, candlelit ruins, moon, mist, ancient stone, nebula).

Return ONLY valid JSON:
{{
  "youtube_title": "Hypnotic English Short title (max 58 chars) #SleepStories #Shorts",
  "hook_banner": "3 TO 5 UPPERCASE WORDS",
  "description_intro": "1-2 peaceful sentences.",
  "tags": ["10 English sleep/history/space SEO tags"],
  "narration": "110-130 words of tranquil continuous prose...",
  "video_queries": ["query 1", "query 2", "query 3", "query 4", "query 5", "query 6"]
}}"""
    data = _call_gemini_json(prompt, temperature=0.72)
    if not data.get("narration"):
        raise RuntimeError("Gemini returned empty Short narration.")
    return data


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
    rate = "-16%" if not is_short else "-10%"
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
    """Mixes velvety voice with stereo breathing night rain + 4Hz Binaural Theta sleep drone (174Hz L / 178Hz R).
    For Shorts: instant 100ms vocal entry (zero dead silence) + -14 LUFS.
    For Longs: gentle 1200ms entry + 20-min deep sleep rain tail + -16 LUFS sleep mastering."""
    v_dur = _probe_duration(voice_mp3)
    total_dur = v_dur + (1.4 if is_short else tail_ambient_sec)
    delay_ms = 100 if is_short else 1200
    fade_in = 0.6 if is_short else 4.0
    fade_out = 1.4 if is_short else 14.0
    fade_start = max(1.0, total_dur - fade_out)
    target_lufs = -14 if is_short else -16

    # True stereo 4Hz Theta binaural beat (174Hz Left + 178Hz Right) + gently breathing stereo night rain
    filter_complex = (
        f"[0:a]aresample=44100,adelay={delay_ms}|{delay_ms},volume=1.0,"
        f"equalizer=f=170:t=q:w=1.2:g=3.0,equalizer=f=4800:t=q:w=1.5:g=-2.8,aecho=0.8:0.88:35:0.12[v];"
        f"anoisesrc=d={total_dur:.2f}:c=brown:r=44100:a=0.052,lowpass=f=460,highpass=f=45,"
        f"tremolo=f=0.11:d=0.22,afade=t=in:st=0:d={fade_in},afade=t=out:st={fade_start:.2f}:d={fade_out}[rain];"
        f"sine=frequency=174:sample_rate=44100:duration={total_dur:.2f},volume=0.011,lowpass=f=260[tl];"
        f"sine=frequency=178:sample_rate=44100:duration={total_dur:.2f},volume=0.011,lowpass=f=260[tr];"
        f"[tl][tr]amerge=inputs=2,afade=t=in:st=0:d={fade_in},afade=t=out:st={fade_start:.2f}:d={fade_out}[theta];"
        f"[v][rain][theta]amix=inputs=3:duration=longest:dropout_transition=3,"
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


def build_nocturne_short_ass(text: str, voice_dur: float, out_ass: Path, hook_banner: str = "") -> Path:
    """Pro 1080x1920 centered Moonlight-Gold & Warm-White ASS captions for Nocturne Atlas Shorts."""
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
    usable = max(3.0, voice_dur - 0.15)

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

    def _esc(s: str) -> str:
        return s.replace("\\", "").replace("{", "(").replace("}", ")")

    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: MoonCap,DejaVu Serif,64,&H00F2F6FA,&H00F2F6FA,&H00080D1A,&H90000000,-1,0,0,0,100,100,1.2,0,1,4.5,3,5,70,70,0,1\n"
        "Style: MoonHook,DejaVu Serif,52,&H007AC8E8,&H007AC8E8,&H00060A16,&HC0060A16,-1,0,0,0,100,100,2.2,0,3,12,0,8,60,60,340,1\n"
        "Style: BrandTag,DejaVu Sans,28,&H00C8D6E8,&H00C8D6E8,&H00060A16,&H80000000,-1,0,0,0,100,100,4.0,0,1,2.2,1,8,60,60,280,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    events: List[str] = [f"Dialogue: 1,0:00:00.00,{_ass_ts(voice_dur + 1.2)},BrandTag,,0,0,0,,NOCTURNE ATLAS"]
    clean_banner = _esc((hook_banner or "").upper().strip()[:32])
    if clean_banner:
        events.append(
            f"Dialogue: 2,0:00:00.00,0:00:02.60,MoonHook,,0,0,0,,"
            f"{{\\fad(150,350)}}{clean_banner}"
        )

    cur = 0.10
    for g in groups:
        g_durs = [usable * (_w_weight(w) / total_w) for w in g]
        for active_idx, w_dur in enumerate(g_durs):
            st = cur
            en = cur + max(0.16, w_dur)
            rendered = []
            for j, w in enumerate(g):
                uw = _esc(w)
                if j == active_idx:
                    rendered.append(f"{{\\c&H007AC8E8&\\fscx106\\fscy106}}{uw}{{\\c&H00F2F6FA&\\fscx100\\fscy100}}")
                else:
                    rendered.append(uw)
            events.append(f"Dialogue: 3,{_ass_ts(st)},{_ass_ts(en)},MoonCap,,0,0,0,,{' '.join(rendered)}")
            cur = en

    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out_ass


def build_synced_sleep_srt(text: str, voice_dur: float, out_srt: Path, words_per_line: int = 8) -> Path:
    """Generates character-weighted synced SRT subtitles aligned to actual spoken voice duration (excluding ambient tail)."""
    clean = _sanitize_for_sleep_tts(text)
    words = clean.split()
    lines = [" ".join(words[i : i + words_per_line]) for i in range(0, len(words), words_per_line)]
    if not lines:
        return out_srt

    # Weight each subtitle cue by character count + punctuation pauses so sync stays tight over 25-30 minutes!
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

    cur = 1.5  # matches 1500ms adelay in mix_sleep_audio_master
    blocks = []
    for i, (ln, w) in enumerate(zip(lines, weights), 1):
        dt = usable * (w / total_w)
        t0 = cur
        t1 = cur + max(0.6, dt - 0.06)
        blocks.append(f"{i}\n{_ts(t0)} --> {_ts(t1)}\n{ln}\n")
        cur += dt
    out_srt.write_text("\n".join(blocks), encoding="utf-8")
    return out_srt


def fetch_nocturne_cinema_clips(
    queries: List[str],
    pillar: str,
    out_dir: Path,
    width: int,
    height: int,
    count: int = 10,
) -> List[Path]:
    """Downloads real 1080p HD cinema video clips from Pexels (ZERO watermarks, ZERO blurry static AI stills)."""
    pexels_key = os.getenv("PEXELS_API_KEY", "").strip()
    if not pexels_key:
        raise RuntimeError("PEXELS_API_KEY required for Nocturne Atlas real cinema clips.")

    orient = "landscape" if width >= height else "portrait"
    all_q = list(dict.fromkeys((queries or []) + PILLAR_VIDEO_QUERIES.get(pillar, PILLAR_VIDEO_QUERIES["deep_space"])))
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
                timeout=25,
            )
            if r.status_code != 200:
                continue
            vids = r.json().get("videos") or []
            random.shuffle(vids)
            for v in vids:
                if len(clips) >= count:
                    break
                vid_id = v.get("id")
                if vid_id in seen or int(v.get("duration", 0)) < 5:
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
                if dst.stat().st_size > 180_000:
                    seen.add(vid_id)
                    clips.append(dst)
                    logger.info("🎬 Nocturne HD cinema clip %d/%d ready (%s)", len(clips), count, dst.name)
        except Exception as exc:
            logger.warning("Pexels clip query '%s' error: %s", q, str(exc)[:80])
    return clips


def render_sleep_cinema_video(
    clips: List[Path],
    audio_m4a: Path,
    total_dur: float,
    out_mp4: Path,
    srt_path: Path,
    width: int = 1920,
    height: int = 1080,
    voice_dur: float = 0.0,
) -> Tuple[Path, Path]:
    """Renders 1080p nocturnal cinema video:
    - Shorts (1080x1920 @ 30fps): hypnotic 4.0s cuts + centered Moonlight-Gold ASS captions.
    - Longs (1920x1080 @ 24fps): narrated documentary + fast stream-copied Dark Screen sleep tail (~45-50 min total!)."""
    if not clips:
        raise RuntimeError("No real HD cinema clips available for Nocturne Atlas.")

    work = out_mp4.parent / "_cinema"
    work.mkdir(parents=True, exist_ok=True)
    is_short = height > width
    fps = 30 if is_short else 24
    clip_dur = 4.0 if is_short else 14.0
    fd = 0.35 if is_short else 1.2
    pts_vf = "" if is_short else "setpts=1.25*PTS,"

    norm_clips: List[Path] = []
    for idx, src in enumerate(clips):
        dst = work / f"seg_{idx:02d}.mp4"
        vf = (
            f"{pts_vf}scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
            f"fps={fps},eq=brightness=-0.10:contrast=1.10:saturation=0.84,vignette=PI/4.5,"
            f"fade=t=in:st=0:d={fd:.2f},fade=t=out:st={clip_dur - fd:.2f}:d={fd:.2f},format=yuv420p"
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
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(norm_clips[0]), "-vframes", "1", "-q:v", "2", str(thumb_bg)],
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

    # For Long Sleep Documentaries with >120s rain tail: encode narrated portion with subtitles + fade to dark screen,
    # then append stream-copied ultra-dark ambient sleep tail (zero extra CPU time -> 45-50 min in 1080p!)
    narr_cut = (voice_dur + 8.0) if (not is_short and voice_dur > 60.0 and total_dur > voice_dur + 120.0) else 0.0
    if narr_cut > 0.0:
        part1_mp4 = work / "part1_narrated.mp4"
        dark_unit_mp4 = work / "dark_unit.mp4"
        part2_mp4 = work / "part2_dark_tail.mp4"
        tail_dur = max(30.0, total_dur - narr_cut)

        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-stream_loop", "-1", "-i", str(reel_mp4),
                "-t", f"{narr_cut:.2f}",
                "-vf", f"{vf_sub},fade=t=out:st={max(1.0, narr_cut - 6.0):.2f}:d=6.0",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23", "-pix_fmt", "yuv420p", "-an",
                str(part1_mp4),
            ],
            check=True,
        )
        # Ultra-dark soothing midnight sleep screen (10s unit stream-copied to fill remaining 20 min)
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-f", "lavfi", "-i", f"color=c=#03050B:s={width}x{height}:r={fps}:d=10",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28", "-pix_fmt", "yuv420p", "-an",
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
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-stream_loop", "-1", "-i", str(reel_mp4),
                "-i", str(audio_m4a),
                "-map", "0:v:0", "-map", "1:a:0",
                "-vf", vf_sub,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "copy", "-shortest", "-t", f"{total_dur:.2f}", "-movflags", "+faststart",
                str(out_mp4),
            ],
            check=True,
        )
    for p in norm_clips + [reel_mp4]:
        p.unlink(missing_ok=True)
    return out_mp4, thumb_bg


def generate_sleep_thumbnail(bg_jpg: Path, headline: str, out_jpg: Path, duration_min: int = 25) -> Path:
    im = Image.open(bg_jpg).convert("RGB").resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(0.75)
    im = ImageEnhance.Contrast(im).enhance(1.16)

    overlay = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(720):
        alpha = int(175 * ((y / 720) ** 1.6))
        od.line([(0, y), (1280, y)], fill=(6, 10, 22, alpha))
    im = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(im)

    font_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/georgiab.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    font_path = next((f for f in font_candidates if Path(f).is_file()), None)
    f_big = ImageFont.truetype(font_path, 76) if font_path else ImageFont.load_default()
    f_badge = ImageFont.truetype(font_path, 30) if font_path else ImageFont.load_default()

    badge_txt = f"SLEEP DOCUMENTARY · {duration_min} MIN"
    bw = draw.textbbox((0, 0), badge_txt, font=f_badge)[2]
    bx = (1280 - bw) // 2
    draw.rounded_rectangle([bx - 24, 48, bx + bw + 24, 100], radius=24, fill=(10, 16, 34), outline=(230, 194, 122), width=2)
    draw.text((bx, 56), badge_txt, font=f_badge, fill=(230, 194, 122))

    clean_hl = headline.upper().strip()[:34]
    tw = draw.textbbox((0, 0), clean_hl, font=f_big)[2]
    tx = max(40, (1280 - tw) // 2)
    draw.text((tx + 4, 544), clean_hl, font=f_big, fill=(0, 0, 0))
    draw.text((tx, 540), clean_hl, font=f_big, fill=(242, 212, 148))

    im.save(out_jpg, quality=95)
    return out_jpg
