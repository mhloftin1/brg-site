#!/usr/bin/env python3
"""Add new Panhandle Lege Brief episodes from the BRG YouTube channel to episodes.json.

Run by .github/workflows/lege-brief-feed.yml. For every video on the channel whose
title starts with "Panhandle Lege Brief, " and that is not in episodes.json yet:
download its audio as MP3 into audio/YYYY-MM-DD.mp3, take the "Today:" paragraph and
the "Sources:" line from the video description, and append the episode. Then
build_feed.py rebuilds feed.xml and index.html. Prints the dates it added.
"""
import json, os, re, subprocess, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
CHANNEL = "https://www.youtube.com/channel/UC9xrzpAU8GHgDfgeFVwkqsw/videos"
PREFIX = "Panhandle Lege Brief, "
CENTRAL = ZoneInfo("America/Chicago")
YTDLP = [sys.executable, "-m", "yt_dlp", "--no-warnings", "--quiet"]


def vid_id(url):
    m = re.search(r"(?:youtu\.be/|v=)([\w-]{11})", url or "")
    return m.group(1) if m else None


def section(desc, label):
    """The paragraph that starts with label, up to the next blank line."""
    m = re.search(rf"^{label}\s*(.+?)(?:\n\s*\n|\Z)", desc, re.S | re.M)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def main():
    path = os.path.join(HERE, "episodes.json")
    data = json.load(open(path, encoding="utf-8"))
    have_ids = {vid_id(e.get("youtube")) for e in data["episodes"]}
    have_dates = {e["date"] for e in data["episodes"]}

    listing = subprocess.run(YTDLP + ["--flat-playlist", "--playlist-end", "30", "-J", CHANNEL],
                             check=True, capture_output=True, text=True)
    entries = json.loads(listing.stdout).get("entries") or []
    added = []
    for ent in entries:
        title = (ent.get("title") or "").strip()
        vid = ent.get("id")
        if not title.startswith(PREFIX) or vid in have_ids:
            continue
        try:
            date = datetime.strptime(title[len(PREFIX):].strip(), "%B %d, %Y").strftime("%Y-%m-%d")
        except ValueError:
            print(f"skip, title has no date: {title}")
            continue
        if date in have_dates:
            continue
        url = f"https://www.youtube.com/watch?v={vid}"
        info = json.loads(subprocess.run(YTDLP + ["-J", url], check=True,
                                         capture_output=True, text=True).stdout)
        out = os.path.join(HERE, "audio", f"{date}.mp3")
        subprocess.run(YTDLP + ["-f", "bestaudio", "-x", "--audio-format", "mp3",
                                "--postprocessor-args", "ffmpeg:-ac 1 -b:a 64k",
                                "-o", out[:-4] + ".%(ext)s", url], check=True)
        desc = info.get("description") or ""
        ts = info.get("timestamp") or info.get("release_timestamp")
        published = (datetime.fromtimestamp(ts, timezone.utc).astimezone(CENTRAL)
                     if ts else datetime.strptime(date + " 07:00", "%Y-%m-%d %H:%M").replace(tzinfo=CENTRAL))
        summary = section(desc, "Today:") or re.sub(r"\s+", " ", desc)[:600]
        sources = section(desc, "Sources:").rstrip(".") or "See the YouTube description"
        data["episodes"].append({
            "date": date,
            "title": title,
            "file": f"audio/{date}.mp3",
            "bytes": os.path.getsize(out),
            "seconds": int(round(info.get("duration") or 0)),
            "published": published.isoformat(timespec="seconds"),
            "youtube": f"https://youtu.be/{vid}",
            "summary": summary,
            "sources": sources,
        })
        have_ids.add(vid)
        have_dates.add(date)
        added.append(date)

    if added:
        data["episodes"].sort(key=lambda e: e["date"])
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
    print("added: " + (", ".join(added) if added else "none"))


if __name__ == "__main__":
    main()
