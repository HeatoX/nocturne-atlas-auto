"""Daily 9:08 PM Network Podcast Report ($0) -> Telegram.

Monitors all 6 autonomous podcasts across Spotify, Apple Podcasts & Amazon Music:
- Live RSS feed health (HTTP 200) & total episodes published
- Real cross-platform MP3 download/stream counts from GitHub Releases API (+24h delta)
- Deterministic CPM-based monthly revenue projection (zero LLM hallucination)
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
    {"name": "Nocturne Atlas", "emoji": "🌙", "repo": "HeatoX/nocturne-atlas-auto", "rss": "https://heatox.github.io/nocturne-atlas-auto/podcast.xml", "cpm": 22.0},
    {"name": "Obsidian Mind", "emoji": "♟️", "repo": "HeatoX/obsidian-mind-auto", "rss": "https://heatox.github.io/obsidian-mind-auto/podcast.xml", "cpm": 20.0},
    {"name": "Vitalis Lab", "emoji": "🧬", "repo": "HeatoX/vitalis-lab-auto", "rss": "https://heatox.github.io/vitalis-lab-auto/podcast.xml", "cpm": 25.0},
    {"name": "Velvet Rain Radio", "emoji": "🌧️", "repo": "HeatoX/velvet-rain-radio-auto", "rss": "https://heatox.github.io/velvet-rain-radio-auto/podcast.xml", "cpm": 15.0},
    {"name": "Malecón Oficial", "emoji": "🎸", "repo": "HeatoX/malecon-oficial-auto", "rss": "https://heatox.github.io/malecon-oficial-auto/podcast.xml", "cpm": 6.0},
    {"name": "ZukuBum Kids", "emoji": "🦕", "repo": "HeatoX/zukubum-kids-auto", "rss": "https://heatox.github.io/zukubum-kids-auto/podcast.xml", "cpm": 5.0},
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


def _inspect_show(show: Dict[str, Any], gh_token: str) -> Dict[str, Any]:
    rss_ok = False
    ep_count = 0
    latest_ep = "—"
    try:
        r = requests.get(show["rss"], timeout=20)
        if r.status_code == 200:
            rss_ok = True
            root = ET.fromstring(r.content)
            items = root.findall("./channel/item")
            ep_count = len(items)
            if items:
                t_el = items[0].find("title")
                if t_el is not None and t_el.text:
                    latest_ep = t_el.text.strip()[:48]
    except Exception as exc:
        logger.warning("RSS check error (%s): %s", show["name"], exc)

    total_dl = 0
    top_ep = ""
    top_dl = -1
    headers = {"Accept": "application/vnd.github+json"}
    if gh_token:
        headers["Authorization"] = f"Bearer {gh_token}"
    try:
        rel = requests.get(f"https://api.github.com/repos/{show['repo']}/releases/tags/podcast-audio", headers=headers, timeout=20)
        if rel.status_code == 200:
            for asset in rel.json().get("assets", []):
                if str(asset.get("name", "")).lower().endswith(".mp3"):
                    cnt = int(asset.get("download_count", 0))
                    total_dl += cnt
                    if cnt > top_dl:
                        top_dl = cnt
                        top_ep = str(asset.get("name", ""))[:40]
    except Exception as exc:
        logger.warning("GitHub Releases API error (%s): %s", show["name"], exc)

    return {
        "name": show["name"],
        "emoji": show["emoji"],
        "rss_ok": rss_ok,
        "episodes": ep_count,
        "latest_ep": latest_ep,
        "downloads": total_dl,
        "top_ep": top_ep,
        "cpm": show["cpm"],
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
        logger.info("✅ Daily Podcast Report sent to Telegram.")


def main() -> None:
    gh_token = os.getenv("GITHUB_TOKEN", "").strip()
    hist = _load_history()
    prev_map: Dict[str, int] = {}
    if hist.get("snapshots"):
        last = hist["snapshots"][-1]
        for s in last.get("shows", []):
            prev_map[s["name"]] = int(s.get("downloads", 0))

    results = [_inspect_show(s, gh_token) for s in PODCAST_NETWORK]
    today = datetime.date.today().isoformat()

    total_eps = 0
    total_dl = 0
    total_delta = 0
    est_monthly_usd = 0.0
    lines = [
        f"🎙️📊 REPORTE DIARIO DE PODCASTS ({today})",
        "Spotify + Apple Podcasts + Amazon Music",
        "",
    ]

    for r in results:
        prev = prev_map.get(r["name"], r["downloads"])
        delta = max(0, r["downloads"] - prev)
        total_eps += r["episodes"]
        total_dl += r["downloads"]
        total_delta += delta

        # Deterministic 30-day projection from daily rate (fallback to cumulative/7 on day 1)
        daily_rate = delta if prev_map else max(0.0, r["downloads"] / 7.0)
        monthly_listens = daily_rate * 30.0
        show_usd = (monthly_listens / 1000.0) * float(r["cpm"])
        est_monthly_usd += show_usd

        status = "✅" if r["rss_ok"] else "⚠️ RSS"
        delta_str = f" (+{delta} hoy)" if delta > 0 else ""
        lines.append(f"{r['emoji']} {r['name']} {status}")
        lines.append(f"   📻 {r['episodes']} ep. | 🎧 {r['downloads']} escuchas/descargas{delta_str}")

    lines += [
        "",
        f"📈 TOTAL RED (6 Podcasts): {total_eps} episodios | {total_dl} escuchas/descargas (+{total_delta} hoy)",
        f"💰 Estimado mensual (CPM real podcast): ${est_monthly_usd:,.2f}/mes",
        "ℹ️ Nota: El desglose exacto por plataforma/pagos se revisa directo en creators.spotify.com y podcastsconnect.apple.com.",
    ]

    _send_telegram("\n".join(lines))

    hist.setdefault("snapshots", []).append({
        "date": today,
        "total_episodes": total_eps,
        "total_downloads": total_dl,
        "shows": [{"name": r["name"], "episodes": r["episodes"], "downloads": r["downloads"]} for r in results],
    })
    _save_history(hist)


if __name__ == "__main__":
    main()
