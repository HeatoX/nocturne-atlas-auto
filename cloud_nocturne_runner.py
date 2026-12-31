"""Nocturne Atlas (@NocturneAtlasWorld) — Autonomous $0 Cloud Runner."""

from __future__ import annotations

import argparse
import datetime
import json
import logging
import os
import random
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import quote_plus

import requests

from sleep_engine import (
    build_nocturne_short_ass,
    build_synced_sleep_srt,
    fetch_nocturne_cinema_clips,
    generate_sleep_documentary_script,
    generate_sleep_short_script,
    generate_sleep_thumbnail,
    mix_sleep_audio_master,
    render_sleep_cinema_video,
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
        try:
            _gb_p = ROOT / "brain" / "growth_brain.json"
            if _gb_p.is_file():
                _rec = json.loads(_gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}
                _win = {w.lower() for s in (_rec.get("topics_to_double_down") or []) for w in re.findall(r"[a-zA-Z]{4,}", str(s))}
                _bad = {w.lower() for s in (_rec.get("angles_to_avoid") or []) for w in re.findall(r"[a-zA-Z]{4,}", str(s))}
                if _win or _bad:
                    scored = []
                    for item in fresh:
                        tw = {w.lower() for w in re.findall(r"[a-zA-Z]{4,}", f"{item.get('title','')} {item.get('pillar','')} {item.get('hook','')}")}
                        scored.append((max(0.2, 1.0 + 2.2 * len(tw & _win) - 0.8 * len(tw & _bad)), item))
                    scored.sort(key=lambda x: x[0], reverse=True)
                    top = scored[:5]
                    return random.choices([x[1] for x in top], weights=[x[0] for x in top], k=1)[0]
        except Exception:
            pass
        return random.choice(fresh)
    # Infinite original Sleep Documentary topic generator via Gemini once catalog finishes
    try:
        from sleep_engine import _call_gemini_json
        avoid = list(used)[-20:]
        gen = _call_gemini_json(
            f"Generate 1 brand-new, high-CTR English Sleep History / Deep Space / Lost Civilizations documentary topic NOT in {avoid}. "
            f'Return JSON: {{"pillar": "ancient_history", "title": "soothing nocturnal title", "hook": "1 calm sentence premise"}}',
            temperature=0.82,
        )
        if gen.get("title"):
            return gen
    except Exception:
        pass
    return random.choice(SLEEP_TOPICS)


def _compute_bedtime_publish_at_iso(mode: str) -> Optional[str]:
    """Schedule premiere for US bedtime peak (Long: 01:00 UTC = 8 PM EST; Short: 23:30 UTC = 6:30 PM EST)."""
    now = datetime.datetime.now(datetime.timezone.utc)
    if mode == "long":
        target = now.replace(hour=1, minute=0, second=0, microsecond=0)
        if target <= now:
            target += datetime.timedelta(days=1)
    else:
        target = now.replace(hour=23, minute=30, second=0, microsecond=0)
    if (target - now).total_seconds() < 900:
        return None
    return target.strftime("%Y-%m-%dT%H:%M:%SZ")


def _upload_to_youtube(
    video_path: Path,
    title: str,
    description: str,
    tags: List[str],
    thumbnail_path: Optional[Path] = None,
    privacy: str = "public",
    publish_at_iso: Optional[str] = None,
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
    status_body: Dict[str, Any] = {
        "privacyStatus": privacy,
        "selfDeclaredMadeForKids": False,
        "embeddable": True,
    }
    if publish_at_iso and privacy == "public":
        status_body["privacyStatus"] = "private"
        status_body["publishAt"] = publish_at_iso
        logger.info("Scheduled US bedtime premiere: %s", publish_at_iso)

    body = {
        "snippet": {
            "title": title[:98],
            "description": description[:4900],
            "tags": tags[:25],
            "categoryId": "27",  # Education (highest RPM for Sleep History/Space)
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": status_body,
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


def _notify_telegram(title: str, url: str, mode: str, dur_min: float, podcast_url: str = "", publish_at_iso: Optional[str] = None) -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return
    sched = f"\n📅 Estreno hora dormir EE. UU.: {publish_at_iso}" if publish_at_iso else ""
    tag = "🌙 *NOCTURNE ATLAS — Sleep Documentary*" if mode == "long" else "✨ *NOCTURNE ATLAS — Nocturnal Short*"
    msg = f"{tag}\n\n🎬 *{title}*\n⏱️ Duración: {dur_min:.1f} min{sched}\n"
    if url:
        msg += f"🔗 YouTube: {url}\n"
    if podcast_url:
        msg += f"🎙️ Podcast RSS (Spotify/Apple): {podcast_url}"
    try:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"}, timeout=25)
        if r.status_code != 200:
            requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat_id, "text": msg.replace("*", "")}, timeout=25)
    except Exception as exc:
        logger.warning("Telegram error: %s", exc)


def main() -> None:
    parser = argparse.ArgumentParser(description="Nocturne Atlas — $0 Cloud Sleep Documentary Runner")
    parser.add_argument("--mode", choices=["long", "short"], default="short")
    parser.add_argument("--title", type=str, default="")
    parser.add_argument("--upload-youtube", action="store_true")
    parser.add_argument("--privacy", type=str, default=os.getenv("YOUTUBE_PRIVACY", "public"))
    parser.add_argument("--publish-now", action="store_true", help="Skip US bedtime publishAt scheduling")
    args = parser.parse_args()

    publish_at_iso = None if (args.publish_now or args.privacy != "public") else _compute_bedtime_publish_at_iso(args.mode)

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
        logger.info("🌙 Producing 1080p Long Sleep Documentary (with Dark Screen Tail): %s", topic["title"])
        pkg = generate_sleep_documentary_script(topic)
        chapters = pkg["chapters"]
        full_narration = "\n\n".join(c["narration"] for c in chapters)
        voice_mp3 = synthesize_sleep_voice(full_narration, out_dir / "voice.mp3", is_short=False)
        audio_m4a, total_dur, voice_dur = mix_sleep_audio_master(voice_mp3, out_dir / "master.m4a", tail_ambient_sec=1200, is_short=False)
        srt_file = build_synced_sleep_srt(full_narration, voice_dur, out_dir / "sleep_subs.srt", words_per_line=9)

        ch_queries: List[str] = []
        for ch in chapters:
            if isinstance(ch.get("video_queries"), list):
                ch_queries.extend(str(q).strip() for q in ch["video_queries"] if str(q).strip())
        ch_queries.extend(pkg.get("video_queries") or [])
        clips = fetch_nocturne_cinema_clips(ch_queries, topic.get("pillar", "deep_space"), out_dir / "clips", 1920, 1080, count=32)
        video_mp4, thumb_bg = render_sleep_cinema_video(
            clips, audio_m4a, total_dur, out_dir / "nocturne_sleep_doc.mp4", srt_file, 1920, 1080, voice_dur=voice_dur, chapters=chapters,
        )
        thumb_jpg = generate_sleep_thumbnail(thumb_bg, pkg.get("thumbnail_headline") or topic["title"], out_dir / "thumb.jpg", int(round(total_dur / 60)))

        ch_lines = []
        ch_step = max(90, int(voice_dur // max(1, len(chapters))))
        for ci, ch in enumerate(chapters):
            mm, ss = divmod(ci * ch_step, 60)
            ch_lines.append(f"{mm:02d}:{ss:02d} {ch.get('chapter_title', f'Chapter {ci+1}')}")
        rm, rs = divmod(int(voice_dur + 8), 60)
        ch_lines.append(f"{rm:02d}:{rs:02d} Deep Sleep Rain & Dark Screen (4Hz Theta)")
        chapters_txt = "\n".join(ch_lines)

        clean_ebay_q = re.sub(r"\s+", " ", re.sub(r"[^A-Za-z0-9\s\-]", " ", topic.get("title", ""))).strip()[:65]
        ebay_book_url = (
            f"https://www.ebay.com/sch/i.html?_nkw={quote_plus((clean_ebay_q + ' history book').strip())}"
            "&mkcid=1&mkrid=711-53200-19255-0&siteid=0&campid=5338932253"
            "&customid=nocturne-atlas&toolid=10001&mkevt=1"
        )
        yt_title = pkg.get("youtube_title") or f"{topic['title']} | History to Fall Asleep To (Dark Screen)"
        yt_desc = (
            f"🌙 {pkg.get('description_intro', topic['hook'])}\n\n"
            f"Dim the lights, lower the volume, and drift into deep sleep with 4Hz Theta nocturnal soundscapes and a soothing dark-screen ending.\n\n"
            f"🎧 Listen on Spotify: https://open.spotify.com/show/3iWONu98B2DGRLFhQq2fYj\n\n"
            f"📚 Explore books on this era (eBay): {ebay_book_url}\n"
            f"😴 Sleep headphones for dark-screen listening (eBay): https://www.ebay.com/sch/i.html?_nkw=sleep+headphones+headband&mkcid=1&mkrid=711-53200-19255-0&siteid=0&campid=5338932253&customid=nocturne-atlas&toolid=10001&mkevt=1\n\n"
            f"⏱️ CHAPTERS:\n{chapters_txt}\n\n"
            f"✨ Subscribe to @NocturneAtlasWorld for calm 1080p sleep documentaries every week.\n\n"
            f"Disclosure: When you click on links to eBay in this description and make a purchase, this channel may earn a commission through the eBay Partner Network (at no extra cost to you).\n\n"
            f"#SleepStories #HistoryForSleep #BoringHistoryForSleep #DarkScreenSleep #NocturneAtlas{ai_ht}"
        )
        tags = list(dict.fromkeys((pkg.get("tags") or []) + ["sleep stories", "boring history for sleep", "dark screen sleep", "nocturne atlas", "fall asleep fast", "calm documentary", "4hz theta sleep"]))
        yt_url = _upload_to_youtube(video_mp4, yt_title, yt_desc, tags, thumb_jpg, privacy=args.privacy, publish_at_iso=publish_at_iso) if args.upload_youtube else ""
        if args.upload_youtube and TOKEN_FILE.is_file() and not yt_url:
            raise RuntimeError("Failed uploading Long Sleep Documentary to YouTube.")
        podcast_url = ""
        try:
            from podcast_publisher import publish_podcast_episode
            podcast_url = publish_podcast_episode(
                root_dir=ROOT,
                source_media=audio_m4a,
                title=yt_title,
                description=yt_desc,
                duration_sec=total_dur,
                youtube_url=yt_url,
                config={
                    "slug": "nocturne-atlas",
                    "title": "Nocturne Atlas — Calm History & Space Sleep Stories",
                    "author": "Nocturne Atlas",
                    "description": "Calm, slow-paced nocturnal documentaries about ancient history, forgotten civilizations, and deep space engineered to help you fall asleep peacefully.",
                    "category": "History",
                    "language": "en-us",
                    "email": "pablogonzalez1515@gmail.com",
                    "github_repo": "HeatoX/nocturne-atlas-auto",
                    "pages_base": "https://heatox.github.io/nocturne-atlas-auto",
                    "website": "https://www.youtube.com/@NocturneAtlasWorld",
                },
            ) or ""
        except Exception as _pe:
            logger.warning("Podcast hook skipped: %s", _pe)
        _notify_telegram(yt_title, yt_url, "long", total_dur / 60.0, podcast_url=podcast_url, publish_at_iso=publish_at_iso)
    else:
        logger.info("✨ Producing 1080p Hypnotic Nocturnal Short: %s", topic["title"])
        pkg = generate_sleep_short_script(topic)
        narration = pkg["narration"]
        hook_banner = pkg.get("hook_banner") or "ANCIENT NIGHT SOUNDS"
        era_badge = pkg.get("era_badge") or ""
        voice_mp3 = synthesize_sleep_voice(narration, out_dir / "voice_short.mp3", is_short=True)
        audio_m4a, total_dur, voice_dur = mix_sleep_audio_master(voice_mp3, out_dir / "master_short.m4a", tail_ambient_sec=2, is_short=True)
        ass_file = build_nocturne_short_ass(narration, voice_dur, out_dir / "subs.ass", hook_banner=hook_banner, era_badge=era_badge)

        clips = fetch_nocturne_cinema_clips(pkg.get("video_queries") or [], topic.get("pillar", "deep_space"), out_dir / "clips_s", 1080, 1920, count=14)
        video_mp4, _ = render_sleep_cinema_video(clips, audio_m4a, total_dur, out_dir / "nocturne_short.mp4", ass_file, 1080, 1920)

        yt_title = pkg.get("youtube_title") or f"{topic['title'][:58]} #SleepStories #Shorts"
        if "#shorts" not in yt_title.lower():
            yt_title = f"{yt_title[:86]} #Shorts"
        yt_desc = (
            f"✨ {pkg.get('description_intro', topic['hook'])}\n\n"
            f"🌙 Watch our full 45-minute Dark-Screen sleep documentaries on @NocturneAtlasWorld.\n"
            f"🎧 Listen on Spotify: https://open.spotify.com/show/3iWONu98B2DGRLFhQq2fYj\n\n"
            f"#SleepStories #HistoryForSleep #NocturneAtlas #Shorts{ai_ht}"
        )
        tags = list(dict.fromkeys((pkg.get("tags") or []) + ["sleep stories", "history for sleep", "nocturne atlas", "shorts"]))
        yt_url = _upload_to_youtube(video_mp4, yt_title, yt_desc, tags, None, privacy=args.privacy, publish_at_iso=publish_at_iso) if args.upload_youtube else ""
        if args.upload_youtube and TOKEN_FILE.is_file() and not yt_url:
            raise RuntimeError("Failed uploading Nocturnal Short to YouTube.")
        _notify_telegram(yt_title, yt_url, "short", total_dur / 60.0, publish_at_iso=publish_at_iso)

    state.setdefault("used_titles", []).append(topic["title"])
    state["total_published"] = int(state.get("total_published", 0)) + 1
    _save_state(state)
    logger.info("✨ Nocturne Atlas %s complete in %.1fs", args.mode, time.time() - t0)


if __name__ == "__main__":
    main()
