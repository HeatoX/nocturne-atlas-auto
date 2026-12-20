"""Nocturne Atlas — Autonomous $0 Sleep Documentary & Nocturnal Shorts Engine (English US/UK)."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import random
import re
import subprocess
import time
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

logger = logging.getLogger("NocturneAtlas.Engine")
ROOT = Path(__file__).resolve().parent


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
        for model_id in ("gemini-flash-latest", "gemini-2.5-flash", "gemini-flash-lite-latest"):
            for key in keys:
                try:
                    client = genai.Client(api_key=key, http_options={"api_version": "v1beta"})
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
    """Generates a calm, deeply hypnotic 6-chapter sleep documentary (~2,800-3,400 words = ~24-30 min audio)."""
    gb = _load_growth_directives()
    prompt = f"""You are the lead writer for 'Nocturne Atlas', a prestigious English YouTube sleep documentary channel (like Boring History for Sleep, Get Sleepy, and Calm).
Write a deeply soothing, atmospheric, historically/scientifically rich sleep documentary about:
TOPIC: "{topic['title']}"
PREMISE: "{topic['hook']}"
{gb}
STRICT SLEEP-WRITING RULES:
1. TONE: Whisper-soft, poetic, slow-paced, deeply relaxing, non-stimulating. NO sudden dramatic twists, NO exclamation marks (!), NO loud calls to action, NO "smash subscribe".
2. LENGTH: Write 6 rich, tranquil chapters. Each chapter MUST be 420 to 520 words of continuous, flowing prose (total ~2,700–3,100 words so spoken slowly at sleep pace it lasts ~24–28 minutes).
3. OPENING: Gently invite the listener to settle in, dim the lights, and drift back in time or across the cosmos.
4. CLOSING: Gradually grow softer, slower, and sleepier in Chapter 6, ending with a gentle goodnight whisper.
5. VISUALS: For each of the 6 chapters, provide 3 distinct, ultra-dark nocturnal cinematic image prompts in English (18 prompts total) — candlelit, moonlit, starry, dim obsidian-indigo & warm gold palette, NO bright white backgrounds, NO text.

Return ONLY valid JSON:
{{
  "youtube_title": "Compelling calm English sleep title (max 78 chars, e.g. 'Ancient Alexandria at Night | History to Fall Asleep To')",
  "thumbnail_headline": "SHORT 2-4 WORD GOLD TITLE (e.g. 'ALEXANDRIA AT NIGHT')",
  "description_intro": "2 calming sentences describing this nocturnal journey.",
  "tags": ["15 high-RPM English sleep documentary SEO tags"],
  "chapters": [
    {{
      "chapter_title": "Chapter 1: ...",
      "narration": "420-520 words of calm, flowing sleep prose...",
      "visual_prompts": [
        "Dark nocturnal cinematic wide shot, ...",
        "Candlelit atmospheric wide painting, ...",
        "Moonlit quiet wide scene, ..."
      ]
    }}
  ]
}}"""
    data = _call_gemini_json(prompt, temperature=0.72)
    if not data.get("chapters") or len(data["chapters"]) < 4:
        raise RuntimeError("Gemini returned insufficient chapters for sleep documentary.")
    return data


def generate_sleep_short_script(topic: Dict[str, str]) -> Dict[str, Any]:
    """Generates a soothing 50-60s vertical sleep Short ('A Quiet Thought Before You Sleep')."""
    gb = _load_growth_directives()
    prompt = f"""You are the writer for 'Nocturne Atlas', an English YouTube channel of Ancient History, Deep Space, and Philosophy for Sleep.
Create a deeply calming 55-second vertical YouTube Short (9:16) inspired by:
TOPIC: "{topic['title']}"
{gb}
RULES:
1. TONE: Soothing, hypnotic, gentle wonder. NO shouting, NO exclamation marks, NO jarring cuts.
2. LENGTH: Exact spoken narration of 115 to 135 words in English (lasts ~52-60 seconds when spoken slowly).
3. STRUCTURE: Soft opening ("Before you fall asleep tonight, imagine...") -> mesmerizing tranquil detail -> gentle peaceful closing inviting them to rest.
4. VISUALS: 6 distinct vertical 9:16 dark nocturnal cinematic prompts (midnight indigo, soft candlelight or moonlight, warm antique gold accents, no text).

Return ONLY valid JSON:
{{
  "youtube_title": "Calm English Short title (max 62 chars) #SleepStories #Shorts",
  "description_intro": "1-2 peaceful sentences.",
  "tags": ["10 English sleep/history/space SEO tags"],
  "narration": "115-135 words of tranquil continuous prose...",
  "visual_prompts": ["prompt 1", "prompt 2", "prompt 3", "prompt 4", "prompt 5", "prompt 6"]
}}"""
    data = _call_gemini_json(prompt, temperature=0.7)
    if not data.get("narration"):
        raise RuntimeError("Gemini returned empty Short narration.")
    return data


def _sanitize_for_sleep_tts(text: str) -> str:
    txt = re.sub(r"\[[^\]]*\]", " ", text)
    txt = txt.replace("!", ".").replace("*", "").replace("#", "")
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


async def _edge_tts_chunk(text: str, out_mp3: Path, voice: str, rate: str, pitch: str) -> None:
    import edge_tts
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await asyncio.wait_for(comm.save(str(out_mp3)), timeout=180)


def synthesize_sleep_voice(text: str, out_mp3: Path, is_short: bool = False) -> Path:
    """Synthesizes ultra-calm, velvety English sleep narration at $0 via Edge-TTS."""
    clean = _sanitize_for_sleep_tts(text)
    voice = "en-GB-RyanNeural" if not is_short else "en-US-AndrewMultilingualNeural"
    rate = "-16%" if not is_short else "-10%"
    pitch = "-5Hz" if not is_short else "-3Hz"

    # Split into safe ~2,200-char chunks so Edge-TTS never times out on 3,000-word scripts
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


def mix_sleep_audio_master(voice_mp3: Path, out_m4a: Path, tail_ambient_sec: int = 90) -> Tuple[Path, float]:
    """Mixes voice with a $0 procedural deep-sleep brown-noise + warm 174Hz ambient drone."""
    v_dur = _probe_duration(voice_mp3)
    total_dur = v_dur + tail_ambient_sec
    fade_start = max(1.0, total_dur - 12.0)

    # Procedural warm nocturnal rain/brown-noise + soft 174Hz harmonic pad
    filter_complex = (
        f"[0:a]aresample=44100,adelay=1500|1500,volume=1.0,"
        f"equalizer=f=180:t=q:w=1.2:g=2.5,equalizer=f=4500:t=q:w=1.5:g=-2.5[v];"
        f"anoisesrc=d={total_dur:.2f}:c=brown:r=44100:a=0.045,lowpass=f=420,highpass=f=45,"
        f"afade=t=in:st=0:d=4,afade=t=out:st={fade_start:.2f}:d=12[rain];"
        f"sine=frequency=174:sample_rate=44100:duration={total_dur:.2f},volume=0.012,"
        f"lowpass=f=300,afade=t=in:st=0:d=5,afade=t=out:st={fade_start:.2f}:d=12[drone];"
        f"[v][rain][drone]amix=inputs=3:duration=longest:dropout_transition=3,alimiter=limit=0.92[aout]"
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
    return out_m4a, total_dur


def _is_valid_dark_image(img_path: Path) -> bool:
    """Anti-Black-Screen guard tuned for nocturnal artwork (allows dark moody scenes, rejects pure black/blank)."""
    try:
        im = Image.open(img_path).convert("L")
        if im.width < 320 or im.height < 320:
            return False
        pixels = list(im.resize((64, 64)).getdata())
        mean_luma = sum(pixels) / len(pixels)
        variance = sum((p - mean_luma) ** 2 for p in pixels) / len(pixels)
        return mean_luma >= 8.0 and variance >= 25.0
    except Exception:
        return False


def _generate_procedural_nocturne_image(out_jpg: Path, width: int, height: int, seed: int) -> Path:
    """Guaranteed non-black starry night + crescent horizon fallback if all APIs rate-limit."""
    rng = random.Random(seed)
    im = Image.new("RGB", (width, height), (8, 13, 28))
    draw = ImageDraw.Draw(im)
    for y in range(height):
        t = y / max(1, height - 1)
        r = int(8 + 18 * t)
        g = int(13 + 22 * t)
        b = int(28 + 34 * (1 - abs(t - 0.5)))
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    for _ in range(260):
        x, y = rng.randint(0, width - 1), rng.randint(0, int(height * 0.78))
        rad = rng.choice([1, 1, 1, 2])
        col = rng.choice([(230, 194, 122), (210, 225, 255), (170, 185, 220)])
        draw.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col)
    # Soft moon glow
    mx, my = int(width * rng.uniform(0.3, 0.7)), int(height * rng.uniform(0.22, 0.38))
    mr = int(min(width, height) * 0.08)
    draw.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(235, 210, 155))
    draw.ellipse([mx - int(mr * 0.65), my - mr, mx + int(mr * 1.15), my + mr], fill=(12, 18, 36))
    im = im.filter(ImageFilter.GaussianBlur(radius=0.6))
    im.save(out_jpg, quality=92)
    return out_jpg


def fetch_nocturne_image(prompt: str, out_jpg: Path, width: int, height: int, seed: int) -> Path:
    """Fetches dark nocturnal artwork via Pollinations AI -> Pexels -> Procedural Starry fallback."""
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    styled = (
        f"{prompt}, ultra dark nocturnal atmospheric cinema painting, midnight obsidian indigo and warm antique gold candlelight, "
        f"serene dreamy mood, 8k fine art, no text, no watermark"
    )
    # 1. Pollinations AI ($0)
    for attempt in range(2):
        try:
            url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(styled[:520])}?width={width}&height={height}&seed={seed + attempt * 7}&nologo=true&model=flux"
            r = requests.get(url, timeout=45)
            if r.status_code == 200 and len(r.content) > 12_000:
                out_jpg.write_bytes(r.content)
                if _is_valid_dark_image(out_jpg):
                    return out_jpg
        except Exception:
            time.sleep(2)

    # 2. Pexels dark night/space/ancient fallback ($0)
    pexels_key = os.getenv("PEXELS_API_KEY", "").strip()
    if pexels_key:
        try:
            q = "night sky stars" if width >= height else "moonlight night sky"
            orient = "landscape" if width >= height else "portrait"
            r = requests.get(
                "https://api.pexels.com/v1/search",
                headers={"Authorization": pexels_key},
                params={"query": q, "orientation": orient, "per_page": 15},
                timeout=20,
            )
            photos = (r.json().get("photos") or []) if r.status_code == 200 else []
            if photos:
                pick = photos[seed % len(photos)]
                img_url = pick["src"].get("large2x") or pick["src"].get("large")
                ir = requests.get(img_url, timeout=25)
                if ir.status_code == 200 and len(ir.content) > 12_000:
                    out_jpg.write_bytes(ir.content)
                    if _is_valid_dark_image(out_jpg):
                        return out_jpg
        except Exception:
            pass

    # 3. Guaranteed procedural starry fallback
    return _generate_procedural_nocturne_image(out_jpg, width, height, seed)


def render_sleep_video(
    images: List[Path],
    audio_m4a: Path,
    total_dur: float,
    out_mp4: Path,
    width: int = 1280,
    height: int = 720,
    srt_path: Optional[Path] = None,
) -> Path:
    """Renders dim, hypnotic slow-drift Ken Burns video (fast & crisp for GitHub Actions CPU)."""
    n = max(1, len(images))
    seg_dur = total_dur / n
    fps = 24
    seg_files: List[Path] = []
    work_dir = out_mp4.parent / "_segs"
    work_dir.mkdir(parents=True, exist_ok=True)

    for idx, img in enumerate(images):
        seg_out = work_dir / f"seg_{idx:03d}.mp4"
        frames = max(24, int(round(seg_dur * fps)))
        # Gentle alternating slow zoom-in / zoom-out (sleep-friendly, never dizzying)
        if idx % 2 == 0:
            z_expr = f"1.0+0.08*on/{frames}"
        else:
            z_expr = f"1.08-0.08*on/{frames}"
        vf = (
            f"scale={width*2}:{height*2}:force_original_aspect_ratio=increase,"
            f"crop={width*2}:{height*2},"
            f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps={fps},"
            f"eq=brightness=-0.08:contrast=1.06:saturation=0.85,"
            f"fade=t=in:st=0:d=1.2,fade=t=out:st={max(0.5, seg_dur - 1.2):.2f}:d=1.2,"
            f"format=yuv420p"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-loop", "1", "-i", str(img),
                "-vf", vf,
                "-t", f"{seg_dur:.2f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-an",
                str(seg_out),
            ],
            check=True,
        )
        seg_files.append(seg_out)

    concat_txt = work_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in seg_files), encoding="utf-8")

    if srt_path and srt_path.is_file():
        srt_esc = srt_path.resolve().as_posix().replace(":", r"\:")
        style = (
            "FontName=DejaVu Serif,FontSize=15,PrimaryColour=&H007AC2E6,"
            "OutlineColour=&H00120D08,BorderStyle=1,Outline=1.5,Shadow=1,Alignment=2,MarginV=60"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-i", str(audio_m4a),
                "-vf", f"subtitles='{srt_esc}':force_style='{style}'",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                "-c:a", "copy", "-shortest", "-movflags", "+faststart",
                str(out_mp4),
            ],
            check=True,
        )
    else:
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-i", str(audio_m4a),
                "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart",
                str(out_mp4),
            ],
            check=True,
        )

    for p in seg_files:
        p.unlink(missing_ok=True)
    concat_txt.unlink(missing_ok=True)
    return out_mp4


def build_simple_srt(text: str, duration: float, out_srt: Path) -> Path:
    """Generates clean, gently paced SRT subtitles for 60s vertical sleep Shorts."""
    words = _sanitize_for_sleep_tts(text).split()
    chunk_size = 7
    lines = [" ".join(words[i : i + chunk_size]) for i in range(0, len(words), chunk_size)]
    if not lines:
        return out_srt
    usable = max(5.0, duration - 3.0)
    step = usable / len(lines)

    def _ts(sec: float) -> str:
        ms = int(round((sec - int(sec)) * 1000))
        s = int(sec)
        h, s = divmod(s, 3600)
        m, s = divmod(s, 60)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    blocks = []
    for i, ln in enumerate(lines, 1):
        t0 = 1.5 + (i - 1) * step
        t1 = min(duration - 0.5, t0 + step - 0.05)
        blocks.append(f"{i}\n{_ts(t0)} --> {_ts(t1)}\n{ln}\n")
    out_srt.write_text("\n".join(blocks), encoding="utf-8")
    return out_srt


def generate_sleep_thumbnail(bg_jpg: Path, headline: str, out_jpg: Path, duration_min: int = 25) -> Path:
    """Creates a prestige 1280x720 dark-cinema + antique gold YouTube Sleep Thumbnail."""
    im = Image.open(bg_jpg).convert("RGB").resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(0.62)
    im = ImageEnhance.Contrast(im).enhance(1.12)

    # Bottom + center subtle dark vignette for razor-sharp gold text legibility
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

    # Top pill badge
    badge_txt = f"SLEEP DOCUMENTARY · {duration_min} MIN"
    bw = draw.textbbox((0, 0), badge_txt, font=f_badge)[2]
    bx = (1280 - bw) // 2
    draw.rounded_rectangle([bx - 24, 48, bx + bw + 24, 100], radius=24, fill=(10, 16, 34), outline=(230, 194, 122), width=2)
    draw.text((bx, 56), badge_txt, font=f_badge, fill=(230, 194, 122))

    # Main headline centered in lower third
    clean_hl = headline.upper().strip()[:36]
    tw = draw.textbbox((0, 0), clean_hl, font=f_big)[2]
    tx = max(40, (1280 - tw) // 2)
    ty = 540
    draw.text((tx + 4, ty + 4), clean_hl, font=f_big, fill=(0, 0, 0))
    draw.text((tx, ty), clean_hl, font=f_big, fill=(242, 212, 148))

    im.save(out_jpg, quality=94)
    return out_jpg
