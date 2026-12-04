"""Artwork for The Panhandle Legislative Brief (Bowie Research Group).

One design, many sizes: the 26 Panhandle counties (PRPC region) in gold with
county lines, the top of the Texas outline fading to the south, Amarillo starred,
and seven more towns dotted. County lines and the state outline come from the
Census Bureau 2023 cartographic boundary file (1:500,000), stored in
panhandle.json next to this script. Town points were checked to fall inside
their own counties.

Usage (from anywhere):
  python3 plb_art.py card  --date "Friday, December 4, 2026" --out card.png
  python3 plb_art.py card  --date "Saturday, December 5, 2026" --weekly --out card.png
  python3 plb_art.py profile|cover|showart|og --out file.png
"""
import argparse, json, math, os
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape

HERE = os.path.dirname(os.path.abspath(__file__))
NAVY = (27, 58, 92); GOLD = (201, 162, 58); WHITE = (255, 255, 255)
MUTE = (176, 190, 197); GRAY = (176, 190, 197)
FONT_DIRS = ["/usr/share/fonts/truetype/liberation", "/usr/share/fonts/truetype/dejavu"]


def font(bold, size):
    names = (["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"] if bold
             else ["LiberationSans-Regular.ttf", "DejaVuSans.ttf"])
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


DATA = json.load(open(os.path.join(HERE, "panhandle.json")))
COUNTIES = {n: shape(g) for n, g in DATA["counties"].items()}
TOWNS = {c: tuple(v) for c, v in DATA["cities"].items()}
_state = shape(DATA["state"])
STATE = max(_state.geoms, key=lambda p: p.area) if _state.geom_type != "Polygon" else _state
MINX, MAXY = -103.042, 36.500
K = math.cos(math.radians(35.4))
LABEL = {"Amarillo": (1.0, -2.1), "Canyon": (0.7, -0.75), "Borger": (0.7, -0.85),
         "Pampa": (0.7, -0.85), "Dumas": (0.7, -0.85), "Hereford": (0.7, -0.6),
         "Dalhart": (0.7, -0.85), "Perryton": (0.7, -0.85)}


def polys(g):
    return [g] if g.geom_type == "Polygon" else list(g.geoms)


def star(dr, c, r, fill, outline):
    pts = [(c[0] + (r if i % 2 == 0 else r * .42) * math.cos(-math.pi / 2 + i * math.pi / 5),
            c[1] + (r if i % 2 == 0 else r * .42) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
    dr.polygon(pts, fill=fill, outline=outline)


def draw_map(im, ox, oy, s, labels=True, towns=True, fade_from=None, fade_to=None, label_px=None):
    """Panhandle top-left corner at (ox, oy); s = pixels per degree of latitude."""
    dr = ImageDraw.Draw(im)
    T = lambda x, y: (ox + (x - MINX) * K * s, oy + (MAXY - y) * s)
    lw_state = max(2, int(s / 55)); lw_cty = max(1, int(s / 80))
    dr.line([T(*p) for p in STATE.exterior.coords], fill=MUTE, width=lw_state, joint="curve")
    if fade_from is not None:
        ov = Image.new("RGB", im.size, NAVY); m = Image.new("L", im.size, 0); md = ImageDraw.Draw(m)
        for y in range(int(fade_from), int(fade_to)):
            md.line([(0, y), (im.size[0], y)], fill=int(255 * max(0.0, (y - fade_from) / (fade_to - fade_from)) ** 1.2))
        md.rectangle([0, int(fade_to), im.size[0], im.size[1]], fill=255)
        im.paste(ov, (0, 0), m); dr = ImageDraw.Draw(im)
    for g in COUNTIES.values():
        for p in polys(g):
            dr.polygon([T(*xy) for xy in p.exterior.coords], fill=GOLD)
    for g in COUNTIES.values():
        for p in polys(g):
            dr.line([T(*xy) for xy in p.exterior.coords], fill=NAVY, width=lw_cty, joint="curve")
    if not towns:
        return
    fs = label_px or max(12, int(s * 0.095))
    for c, (x, y) in TOWNS.items():
        if c != "Amarillo" and not labels:
            continue
        px, py = T(x, y)
        if c == "Amarillo":
            star(dr, (px, py), s * 0.075, WHITE, NAVY)
        else:
            r = max(3, s * 0.022)
            dr.ellipse([px - r, py - r, px + r, py + r], fill=WHITE, outline=NAVY, width=max(1, int(s / 90)))
        if labels:
            dx, dy = LABEL[c]; f = font(True, int(fs * (1.25 if c == "Amarillo" else 1)))
            dr.text((px + dx * fs, py + dy * fs * 0.55), c, font=f, fill=NAVY,
                    stroke_width=max(2, fs // 6), stroke_fill=GOLD)


def map_size(s):
    return (103.042 - 99.998) * K * s, (36.5 - 34.313) * s


def profile(S=2048):
    im = Image.new("RGB", (S, S), NAVY)
    s = S * 0.235; w, h = map_size(s)
    draw_map(im, (S - w) / 2, S * 0.24, s, labels=False, fade_from=S * 0.62, fade_to=S * 0.86)
    return im


def _title_block(dr, x, y, size, sub_lines, sub_size, credit, credit_size):
    dr.text((x, y), "The Panhandle", font=font(True, size), fill=WHITE)
    dr.text((x, y + size * 1.13), "Legislative Brief", font=font(True, size), fill=WHITE)
    ry = y + size * 2.45
    dr.rectangle([x, ry, x + size * 1.8, ry + max(6, size // 10)], fill=GOLD)
    yy = ry + size * 0.45
    for line in sub_lines:
        dr.text((x, yy), line, font=font(False, sub_size), fill=MUTE); yy += sub_size * 1.45
    if credit:
        dr.text((x, yy + sub_size * 0.6), credit, font=font(False, credit_size), fill=WHITE)


def cover(W=1640, H=624):
    im = Image.new("RGB", (W, H), NAVY)
    draw_map(im, 1040, 95, 150, fade_from=470, fade_to=610, label_px=15)
    dr = ImageDraw.Draw(im)
    _title_block(dr, 245, 140, 84,
                 ["What the Texas Legislature is doing that lands in the Panhandle.",
                  "Weekday mornings, plus a week in review every Saturday."], 26,
                 "A Bowie Research Group production, Amarillo, Texas  |  bowierg.com", 24)
    return im


def og(W=1200, H=630):
    im = Image.new("RGB", (W, H), NAVY)
    draw_map(im, 760, 120, 150, fade_from=500, fade_to=620, label_px=14)
    dr = ImageDraw.Draw(im)
    _title_block(dr, 70, 130, 64,
                 ["What the Texas Legislature is doing", "that lands in the Panhandle.",
                  "Weekdays, plus a Saturday week in review."], 26,
                 "Bowie Research Group  |  bowierg.com", 22)
    return im


def showart(S=3000):
    """Podcast cover (Spotify, Apple, Amazon). Square; title must read at 150 px."""
    im = Image.new("RGB", (S, S), NAVY)
    s = S * 0.20; w, h = map_size(s)
    draw_map(im, (S - w) / 2, S * 0.075, s, labels=False, fade_from=S * 0.50, fade_to=S * 0.585)
    dr = ImageDraw.Draw(im)
    for i, (t, sz) in enumerate([("The Panhandle", 300), ("Legislative Brief", 300)]):
        f = font(True, sz); tw = dr.textlength(t, font=f)
        dr.text(((S - tw) / 2, S * 0.615 + i * sz * 1.12), t, font=f, fill=WHITE)
    dr.rectangle([S / 2 - 260, S * 0.855, S / 2 + 260, S * 0.855 + 26], fill=GOLD)
    f = font(False, 120); t = "Bowie Research Group  |  Amarillo, Texas"; tw = dr.textlength(t, font=f)
    dr.text(((S - tw) / 2, S * 0.89), t, font=f, fill=MUTE)
    return im


def card(date_line, weekly=False, W=1920, H=1080):
    """Episode title card for the YouTube, LinkedIn and Facebook videos."""
    im = Image.new("RGB", (W, H), NAVY)
    draw_map(im, 1160, 150, 215, fade_from=830, fade_to=1040, label_px=22)
    dr = ImageDraw.Draw(im)
    x, y = 140, 250
    if weekly:
        f = font(True, 46); t = "WEEK IN REVIEW"; tw = dr.textlength(t, font=f)
        dr.rectangle([x, y - 120, x + tw + 60, y - 40], fill=GOLD)
        dr.text((x + 30, y - 110), t, font=f, fill=NAVY)
    dr.text((x, y), "The Panhandle", font=font(True, 96), fill=WHITE)
    dr.text((x, y + 110), "Legislative Brief", font=font(True, 96), fill=WHITE)
    dr.rectangle([x, y + 245, x + 170, y + 255], fill=GOLD)
    dr.text((x, y + 290), date_line, font=font(True, 52), fill=WHITE)
    dr.text((x, y + 380), "Bowie Research Group, Amarillo, Texas", font=font(False, 40), fill=GRAY)
    dr.text((x, y + 440), "bowierg.com", font=font(True, 40), fill=GOLD)
    return im


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["card", "profile", "cover", "showart", "og"])
    ap.add_argument("--date", default="")
    ap.add_argument("--weekly", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    img = {"card": lambda: card(a.date, a.weekly), "profile": profile, "cover": cover,
           "showart": showart, "og": og}[a.kind]()
    if a.out.lower().endswith((".jpg", ".jpeg")):
        img.save(a.out, quality=90, optimize=True)
    else:
        img.save(a.out, optimize=True)
    print(a.out, img.size)
