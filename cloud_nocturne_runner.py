"""Nocturne Atlas (@NocturneAtlas) — Autonomous $0 Cloud Runner."""

from __future__ import annotations

import argparse
import json
import logging
import os
import random
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from sleep_engine import (
    build_simple_srt,
    fetch_nocturne_image,
    generate_sleep_documentary_script,
    generate_sleep_short_script,
    generate_sleep_thumbnail,
    mix_sleep_audio_master,
    render_sleep_video,
    synthesize_sleep_voice,
)
from topics_catalog import SLEEP_TOPICS

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("NocturneAtlas.Runner")

ROOT = Path(__file__).resolve().parent
STATE_FILE = ROOT / "brain" / "state.json"
TOKEN_FILE = ROOT / "brain" / "youtube_token.json"


def _load_state() -> Dict[str, Any]:
    if STATE_FILE.is_file():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"used_titles": [], "published_youtube_titles": [], "total_published": 0}


def _save_state(state: Dict[str, Any]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def _is_used(title: str, used: List[str]) -> bool:
    tn = _norm(title)
    t_words = {w for w in tn.split() if len(w) > 3}
    for u in used:
        un = _norm(u)
        if not un:
            continue
        if tn == un or tn in un or un in tn:
            return True
        u_words = {w for w in un.split() if len(w) > 3}
        if t_words and u_words and len(t_words & u_words) / min(len(t_words), len(u_words)) >= 0.65:
            return True
    return False


def _pick_fresh_topic(state: Dict[str, Any], forced_title: str = "") -> Dict[str, str]:
    if forced_title:
        return {"pillar": "custom", "title": forced_title, "hook": "A calm nocturnal documentary journey."}
    used = list(state.get("used_titles", [])) + list(state.get("published_youtube_titles", []))
    fresh = [t for t in SLEEP_TOPICS if not _is_used(t["title"], used)]
    if fresh:
        return random.choice(fresh)
    return random.choice(SLEEP_TOPICS)


def _upload_to_youtube(
    video_path: Path,
    title: str,
    description: str,
    tags: List[str],
    thumbnail_path: Optional[Path] = None,
    privacy: str = "public",
) -> str:
    if not TOKEN_FILE.is_file() or TOKEN_FILE.stat().st_size < 20:
        logger.info("No OAuth token found (%s); skipping YouTube upload.", TOKEN_FILE.name)
        return ""

    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")

    yt = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {
            "title": title[:98],
            "description": description[:4900],
            "tags": tags[:25],
            "categoryId": "27",  # Education (highest RPM for Sleep History/Space)
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
            "embeddable": True,
        },
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    fails = 0
    while resp is None:
        try:
            _, resp = req.next_chunk()
        except Exception as exc:
            fails += 1
            if fails > 6:
                raise
            logger.warning("Upload chunk retry %d: %s", fails, str(exc)[:120])
            time.sleep(5 * fails)
    vid = resp["id"]
    url = f"https://youtu.be/{vid}"
    logger.info("✅ Uploaded to YouTube: %s", url)

    if thumbnail_path and thumbnail_path.is_file():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumbnail_path), mimetype="image/jpeg")).execute()
            logger.info("🖼️ Thumbnail applied.")
        except Exception as exc:
            logger.warning("Thumbnail skipped: %s", exc)
    return url


def _notify_telegram(title: str, url: str, mode: str, dur_min: float) -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return
    tag = "🌙 *NOCTURNE ATLAS — Sleep Documentary*" if mode == "long" else "✨ *NOCTURNE ATLAS — Nocturnal Short*"
    msg = f"{tag}\n\n🎬 *{title}*\n⏱️ Duración: {dur_min:.1f} min\n"
    if url:
        msg += f"🔗 {url}"
    try:
        requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"},
            timeout=25,
        )
    except Exception:
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description="Nocturne Atlas — $0 Cloud Sleep Documentary Runner")
    parser.add_argument("--mode", choices=["long", "short"], default="short")
    parser.add_argument("--title", type=str, default="")
    parser.add_argument("--upload-youtube", action="store_true")
    parser.add_argument("--privacy", type=str, default=os.getenv("YOUTUBE_PRIVACY", "public"))
    args = parser.parse_args()

    t0 = time.time()
    state = _load_state()
    topic = _pick_fresh_topic(state, forced_title=args.title)
    out_dir = ROOT / "output" / f"{args.mode}_{int(t0)}"
    out_dir.mkdir(parents=True, exist_ok=True)
    seed_base = int(t0) % 100000

    # Load daily AI hashtags if available
    ai_ht = ""
    gb_p = ROOT / "brain" / "growth_brain.json"
    if gb_p.is_file():
        try:
            rec_ht = (json.loads(gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}).get("recommended_hashtags") or []
            ai_ht = " " + " ".join(h if str(h).startswith("#") else f"#{h}" for h in rec_ht[:4])
        except Exception:
            pass

    if args.mode == "long":
        logger.info("🌙 Producing Long Sleep Documentary: %s", topic["title"])
        pkg = generate_sleep_documentary_script(topic)
        chapters = pkg["chapters"]
        full_narration = "\n\n".join(c["narration"] for c in chapters)
        voice_mp3 = synthesize_sleep_voice(full_narration, out_dir / "voice.mp3", is_short=False)
        audio_m4a, total_dur = mix_sleep_audio_master(voice_mp3, out_dir / "master.m4a", tail_ambient_sec=90)

        prompts: List[str] = []
        for c in chapters:
            prompts.extend((c.get("visual_prompts") or [])[:3])
        prompts = prompts[:18] or [topic["title"]] * 12

        imgs: List[Path] = []
        for i, pr in enumerate(prompts, 1):
            imgs.append(fetch_nocturne_image(pr, out_dir / f"img_{i:02d}.jpg", 1280, 720, seed_base + i * 31))

        video_mp4 = render_sleep_video(imgs, audio_m4a, total_dur, out_dir / "nocturne_sleep_doc.mp4", 1280, 720)
        thumb_jpg = generate_sleep_thumbnail(imgs[0], pkg.get("thumbnail_headline") or topic["title"], out_dir / "thumb.jpg", int(round(total_dur / 60)))

        yt_title = pkg.get("youtube_title") or f"{topic['title']} | History to Fall Asleep To"
        yt_desc = (
            f"🌙 {pkg.get('description_intro', topic['hook'])}\n\n"
            f"Dim the lights, lower the volume, and drift peacefully into deep sleep with Nocturne Atlas.\n\n"
            f"🎧 Best experienced with headphones or soft speaker volume.\n"
            f"✨ Subscribe to @NocturneAtlas for calm sleep documentaries every week.\n\n"
            f"#SleepStories #HistoryForSleep #NocturneAtlas #DeepSleep #BedtimeStories{ai_ht}"
        )
        tags = list(dict.fromkeys((pkg.get("tags") or []) + ["sleep stories", "boring history for sleep", "nocturne atlas", "fall asleep fast", "calm documentary"]))
        yt_url = _upload_to_youtube(video_mp4, yt_title, yt_desc, tags, thumb_jpg, privacy=args.privacy) if args.upload_youtube else ""
        if args.upload_youtube and TOKEN_FILE.is_file() and not yt_url:
            raise RuntimeError("Failed uploading Long Sleep Documentary to YouTube.")
        _notify_telegram(yt_title, yt_url, "long", total_dur / 60.0)
    else:
        logger.info("✨ Producing Nocturnal Short: %s", topic["title"])
        pkg = generate_sleep_short_script(topic)
        narration = pkg["narration"]
        voice_mp3 = synthesize_sleep_voice(narration, out_dir / "voice_short.mp3", is_short=True)
        audio_m4a, total_dur = mix_sleep_audio_master(voice_mp3, out_dir / "master_short.m4a", tail_ambient_sec=3)
        srt_file = build_simple_srt(narration, total_dur, out_dir / "subs.srt")

        prompts = (pkg.get("visual_prompts") or [])[:6] or [topic["title"]] * 6
        imgs = [fetch_nocturne_image(pr, out_dir / f"simg_{i:02d}.jpg", 720, 1280, seed_base + i * 19) for i, pr in enumerate(prompts, 1)]
        video_mp4 = render_sleep_video(imgs, audio_m4a, total_dur, out_dir / "nocturne_short.mp4", 720, 1280, srt_path=srt_file)

        yt_title = pkg.get("youtube_title") or f"{topic['title'][:58]} #SleepStories #Shorts"
        if "#shorts" not in yt_title.lower():
            yt_title = f"{yt_title[:86]} #Shorts"
        yt_desc = (
            f"✨ {pkg.get('description_intro', topic['hook'])}\n\n"
            f"🌙 Watch our full 30-minute sleep documentaries on @NocturneAtlas.\n\n"
            f"#SleepStories #HistoryForSleep #NocturneAtlas #Shorts{ai_ht}"
        )
        tags = list(dict.fromkeys((pkg.get("tags") or []) + ["sleep stories", "history for sleep", "nocturne atlas", "shorts"]))
        yt_url = _upload_to_youtube(video_mp4, yt_title, yt_desc, tags, None, privacy=args.privacy) if args.upload_youtube else ""
        if args.upload_youtube and TOKEN_FILE.is_file() and not yt_url:
            raise RuntimeError("Failed uploading Nocturnal Short to YouTube.")
        _notify_telegram(yt_title, yt_url, "short", total_dur / 60.0)

    state.setdefault("used_titles", []).append(topic["title"])
    state["total_published"] = int(state.get("total_published", 0)) + 1
    _save_state(state)
    logger.info("✨ Nocturne Atlas %s complete in %.1fs", args.mode, time.time() - t0)


if __name__ == "__main__":
    main()
