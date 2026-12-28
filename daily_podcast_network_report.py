"""Daily 9:08 PM Network Podcast Health Report ($0) -> Telegram.

Monitors the 3 active spoken podcasts (Nocturne Atlas, Obsidian Mind, Vitalis Lab):
- Live RSS feed health (HTTP 200) & total episodes published (+24h new episodes)
- Live audio enclosure MIME check (HTTP 200 + Content-Type: audio/mpeg)
- Honest reminder that real human plays are tracked in Spotify, Apple & Amazon consoles
  (never inflates bot crawler downloads into fake plays or fake CPM revenue).
"""

from __future__ import annotations

import datetime
import json
import logging
import os
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List

import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("PodcastNetworkReport")

ROOT = Path(__file__).resolve().parent
HISTORY_FILE = ROOT / "brain" / "podcast_metrics_history.json"

PODCAST_NETWORK: List[Dict[str, Any]] = [
    {"name": "Nocturne Atlas", "emoji": "🌙", "rss": "https://heatox.github.io/nocturne-atlas-auto/podcast.xml"},
    {"name": "Obsidian Mind", "emoji": "♟️", "rss": "https://heatox.github.io/obsidian-mind-auto/podcast.xml"},
    {"name": "Vitalis Lab", "emoji": "🧬", "rss": "https://heatox.github.io/vitalis-lab-auto/podcast.xml"},
]


def _load_history() -> Dict[str, Any]:
    if HISTORY_FILE.is_file():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"snapshots": []}


def _save_history(data: Dict[str, Any]) -> None:
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    data["snapshots"] = data.get("snapshots", [])[-90:]
    HISTORY_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _inspect_show(show: Dict[str, Any]) -> Dict[str, Any]:
    rss_ok = False
    audio_ok = False
    audio_ctype = ""
    ep_count = 0
    latest_ep = "—"
    try:
        r = requests.get(show["rss"], timeout=20, headers={"User-Agent": "PodcastHealthMonitor/1.0"})
        if r.status_code == 200:
            rss_ok = True
            root = ET.fromstring(r.content)
            items = root.findall("./channel/item")
            ep_count = len(items)
            if items:
                t_el = items[0].find("title")
                if t_el is not None and t_el.text:
                    latest_ep = t_el.text.strip()[:52]
                enc = items[0].find("enclosure")
                eurl = enc.attrib.get("url", "") if enc is not None else ""
                if eurl:
                    hr = requests.head(eurl, allow_redirects=True, timeout=15, headers={"User-Agent": "Spotify/1.0"})
                    audio_ctype = str(hr.headers.get("Content-Type") or "").lower()
                    audio_ok = (hr.status_code == 200) and any(t in audio_ctype for t in ("audio/mpeg", "audio/mp3"))
    except Exception as exc:
        logger.warning("RSS/Audio check error (%s): %s", show["name"], exc)

    return {
        "name": show["name"],
        "emoji": show["emoji"],
        "rss_ok": rss_ok,
        "audio_ok": audio_ok,
        "audio_ctype": audio_ctype,
        "episodes": ep_count,
        "latest_ep": latest_ep,
    }


def _send_telegram(text: str) -> None:
    tok = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    cid = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not tok or not cid:
        logger.info("No Telegram credentials; printing report:\n%s", text)
        return
    url = f"https://api.telegram.org/bot{tok}/sendMessage"
    r = requests.post(url, json={"chat_id": cid, "text": text, "disable_web_page_preview": True}, timeout=25)
    if r.status_code != 200:
        logger.warning("Telegram returned %d: %s", r.status_code, r.text[:200])
    else:
        logger.info("✅ Daily Podcast Health Report sent to Telegram.")


def main() -> None:
    hist = _load_history()
    prev_eps: Dict[str, int] = {}
    if hist.get("snapshots"):
        last = hist["snapshots"][-1]
        for s in last.get("shows", []):
            prev_eps[s["name"]] = int(s.get("episodes", 0))

    results = [_inspect_show(s) for s in PODCAST_NETWORK]
    today = datetime.date.today().isoformat()

    total_eps = 0
    total_new = 0
    lines = [
        f"🎙️ REPORTE DIARIO DE PODCASTS ({today})",
        "Salud técnica RSS + Audio (Spotify / Apple / Amazon)",
        "",
    ]

    for r in results:
        prev = prev_eps.get(r["name"], r["episodes"])
        new_ep = max(0, r["episodes"] - prev)
        total_eps += r["episodes"]
        total_new += new_ep

        rss_badge = "RSS ✅" if r["rss_ok"] else "RSS ⚠️"
        aud_badge = "MP3 ✅" if r["audio_ok"] else f"MP3 ⚠️ ({r['audio_ctype'] or 'err'})"
        new_str = f" (+{new_ep} hoy)" if new_ep > 0 else ""
        lines.append(f"{r['emoji']} {r['name']} — {rss_badge} | {aud_badge}")
        lines.append(f"   📻 {r['episodes']} ep.{new_str} | Último: {r['latest_ep']}")

    lines += [
        "",
        f"📈 TOTAL RED: {total_eps} episodios activos (+{total_new} hoy)",
        "ℹ️ Reproducciones y seguidores reales se ven en creators.spotify.com, podcastsconnect.apple.com y podcasters.amazon.com.",
    ]

    _send_telegram("\n".join(lines))

    hist.setdefault("snapshots", []).append({
        "date": today,
        "total_episodes": total_eps,
        "shows": [
            {"name": r["name"], "episodes": r["episodes"], "rss_ok": r["rss_ok"], "audio_ok": r["audio_ok"]}
            for r in results
        ],
    })
    _save_history(hist)


if __name__ == "__main__":
    main()
