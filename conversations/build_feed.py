#!/usr/bin/env python3
"""Build feed.xml and index.html for Bowie Research Group Conversations with Matt Loftin.

Usage, from the conversations/ folder of the bowierg.com repo:
    python3 build_feed.py
Add an episode by appending an object to episodes.json (number, date, title, guest,
guest_line, file, bytes, seconds, published, youtube, summary, notes) and running
this script. The feed lists newest first. Nothing else on the site is touched.
Built Dec 4, 2026 from podcast/build_feed.py (The Panhandle Legislative Brief).
"""
import json, html, os
from datetime import datetime
from email.utils import format_datetime
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, "episodes.json"), encoding="utf-8"))
show = data["show"]
eps = sorted(data["episodes"], key=lambda e: e["number"], reverse=True)
base = show["base"].rstrip("/")

def rfc(iso):
    return format_datetime(datetime.fromisoformat(iso))

def hms(s):
    s = int(s); return f"{s//3600:02d}:{(s%3600)//60:02d}:{s%60:02d}"

def notes_html(e):
    parts = [f"<p>{html.escape(e['summary'])}</p>"]
    if e.get("notes"):
        parts.append("<ul>" + "".join(f"<li>{html.escape(n)}</li>" for n in e["notes"]) + "</ul>")
    if e.get("guest_line"):
        parts.append(f"<p>{html.escape(e['guest_line'])}</p>")
    if e.get("youtube"):
        parts.append(f'<p>Watch the video: <a href="{html.escape(e["youtube"])}">{html.escape(e["youtube"])}</a></p>')
    parts.append(f"<p>{html.escape(show['episode_footer'])}</p>")
    return "".join(parts)

def notes_text(e):
    t = e["summary"]
    if e.get("notes"):
        t += " " + " ".join(e["notes"])
    if e.get("guest_line"):
        t += " " + e["guest_line"]
    return t + " " + show["episode_footer"]

items = []
for e in eps:
    url = f"{base}/{e['file']}"
    link = e.get("youtube") or f"{base}/#ep-{e['number']}"
    items.append(f"""    <item>
      <title>{escape(e['title'])}</title>
      <link>{escape(link)}</link>
      <guid isPermaLink="false">bowierg-conversations-{int(e['number']):03d}</guid>
      <pubDate>{rfc(e['published'])}</pubDate>
      <description>{escape(notes_text(e))}</description>
      <content:encoded><![CDATA[{notes_html(e)}]]></content:encoded>
      <enclosure url="{escape(url)}" length="{e['bytes']}" type="audio/mpeg"/>
      <itunes:duration>{hms(e['seconds'])}</itunes:duration>
      <itunes:episode>{int(e['number'])}</itunes:episode>
      <itunes:episodeType>full</itunes:episodeType>
      <itunes:explicit>false</itunes:explicit>
      <podcast:episode>{int(e['number'])}</podcast:episode>
      <podcast:person role="host" img="{escape(base)}/{show['host_image']}">Matt Loftin</podcast:person>
      <podcast:person role="guest">{escape(e['guest'])}</podcast:person>
    </item>""")

feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
     xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"
     xmlns:podcast="https://podcastindex.org/namespace/1.0"
     xmlns:atom="http://www.w3.org/2005/Atom"
     xmlns:content="http://purl.org/rss/1.0/modules/content/">
  <channel>
    <title>{escape(show['title'])}</title>
    <link>{escape(base)}/</link>
    <atom:link href="{escape(base)}/feed.xml" rel="self" type="application/rss+xml"/>
    <language>{show['language']}</language>
    <copyright>{escape(show['copyright'])}</copyright>
    <description>{escape(show['description'])}</description>
    <itunes:subtitle>{escape(show['subtitle'])}</itunes:subtitle>
    <itunes:summary>{escape(show['description'])}</itunes:summary>
    <itunes:author>{escape(show['author'])}</itunes:author>
    <itunes:owner>
      <itunes:name>{escape(show['owner_name'])}</itunes:name>
      <itunes:email>{escape(show['owner_email'])}</itunes:email>
    </itunes:owner>
    <itunes:image href="{escape(base)}/{show['image']}"/>
    <image>
      <url>{escape(base)}/{show['image']}</url>
      <title>{escape(show['title'])}</title>
      <link>{escape(base)}/</link>
    </image>
    <itunes:category text="{escape(show['category'])}">
      <itunes:category text="{escape(show['subcategory'])}"/>
    </itunes:category>
    <itunes:explicit>{show['explicit']}</itunes:explicit>
    <itunes:type>episodic</itunes:type>
    <podcast:locked>yes</podcast:locked>
    <podcast:person role="host" img="{escape(base)}/{show['host_image']}">Matt Loftin</podcast:person>
    <lastBuildDate>{rfc(eps[0]['published']) if eps else ''}</lastBuildDate>
{chr(10).join(items)}
  </channel>
</rss>
"""
open(os.path.join(HERE, "feed.xml"), "w", encoding="utf-8").write(feed)

rows = []
for e in eps:
    d = datetime.fromisoformat(e["published"]).strftime("%B %-d, %Y")
    yt = f' · <a href="{html.escape(e["youtube"])}">Watch on YouTube</a>' if e.get("youtube") else ""
    notes = "".join(f"<li>{html.escape(n)}</li>" for n in e.get("notes", []))
    rows.append(f"""      <article class="ep" id="ep-{e['number']}">
        <p class="num">Episode {e['number']}</p>
        <h3>{html.escape(e['title'])}</h3>
        <p class="meta">{d} · {round(int(e['seconds'])/60)} min{yt}</p>
        <audio controls preload="none" src="{html.escape(e['file'])}"></audio>
        <p>{html.escape(e['summary'])}</p>
        {"<ul>" + notes + "</ul>" if notes else ""}
        <p class="meta">{html.escape(e.get('guest_line', ''))}</p>
      </article>""")

links = [l for l in show.get("listen", []) if l.get("url")]
listen_html = '      <div class="sub">\n' + "\n".join(
    f'        <a class="{"pri" if l.get("primary") else ""}" href="{html.escape(l["url"])}">{html.escape(l["name"])}</a>'
    for l in links) + "\n      </div>"

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(show['title'])}</title>
<meta name="description" content="{html.escape(show['subtitle'])}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Bowie Research Group">
<meta property="og:title" content="{html.escape(show['title'])}">
<meta property="og:description" content="{html.escape(show['subtitle'])}">
<meta property="og:url" content="{html.escape(base)}/">
<meta property="og:image" content="{html.escape(base)}/og-card.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(show['title'])}">
<meta name="twitter:image" content="{html.escape(base)}/og-card.jpg">
<link rel="alternate" type="application/rss+xml" title="{html.escape(show['title'])}" href="{html.escape(base)}/feed.xml">
<style>
  body{{font-family:Arial,Helvetica,sans-serif;margin:0;color:#1B3A5C;background:#fff;line-height:1.5}}
  .wrap{{max-width:760px;margin:0 auto;padding:0 16px 48px}}
  nav{{padding:16px 0;border-bottom:1px solid #B0BEC5;font-size:15px}}
  nav a{{color:#1B3A5C;text-decoration:none;margin-right:18px}}
  header{{display:flex;gap:24px;align-items:center;margin:32px 0 16px;flex-wrap:wrap}}
  header img{{width:160px;height:160px;border-radius:8px}}
  h1{{font-size:28px;margin:0 0 6px}}
  h2{{font-size:20px;border-left:4px solid #C9A23A;padding-left:12px;margin:36px 0 12px}}
  h3{{font-size:18px;margin:0 0 4px}}
  .num{{color:#C9A23A;font-weight:bold;font-size:13px;letter-spacing:1px;text-transform:uppercase;margin:0}}
  .meta{{color:#666;font-size:14px;margin:4px 0 8px}}
  .ep{{padding:18px 0;border-bottom:1px solid #B0BEC5}}
  audio{{width:100%;margin:8px 0}}
  .sub a{{display:inline-block;margin:6px 10px 0 0;padding:8px 14px;border:1px solid #2E75B6;border-radius:6px;color:#2E75B6;text-decoration:none;font-size:14px}}
  .sub a.pri{{background:#1B3A5C;border-color:#1B3A5C;color:#fff;font-weight:bold}}
  footer{{margin-top:40px;padding-top:16px;border-top:1px solid #B0BEC5;color:#666;font-size:13px}}
  a{{color:#2E75B6}}
</style>
</head>
<body>
<div class="wrap">
  <nav><a href="/index.html">Home</a><a href="/work.html">Work</a><a href="/workshops.html">Workshops</a><a href="/podcast/">Legislative Brief</a><a href="/conversations/">Conversations</a><a href="/contact.html">Talk to Us</a></nav>
  <header>
    <img src="{html.escape(show['image'])}" alt="{html.escape(show['title'])} cover">
    <div>
      <h1>{html.escape(show['title'])}</h1>
      <p class="meta">{html.escape(show['subtitle'])}</p>
{listen_html}
    </div>
  </header>
  <p>{html.escape(show['description'])}</p>
  <h2>Episodes</h2>
{chr(10).join(rows)}
  <h2>Follow the show</h2>
{listen_html}
  <footer>Bowie Research Group LLC · Amarillo, Texas · <a href="mailto:{html.escape(show['owner_email'])}">{html.escape(show['owner_email'])}</a></footer>
</div>
</body>
</html>
"""
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(page)
print(f"wrote feed.xml ({len(eps)} episodes) and index.html")
