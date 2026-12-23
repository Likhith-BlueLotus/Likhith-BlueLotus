#!/usr/bin/env python3
"""Builds the animated SVGs used by the profile README.

Every SVG is drawn twice, once for GitHub's dark theme and once for light,
and the README picks one with <picture>. Nothing here calls a third-party
service, so the images never break or track visitors.

Edit the data at the top (numbers, roles, stack) and run:

    python3 scripts/build_assets.py
"""
import math
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

SANS = "'Onest','Inter','Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,'SF Mono',SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "dark": dict(bg="#0a0a0a", panel="#131211", line="#2a2826", grid="#1c1b1a",
                 text="#ecebe9", muted="#8f8a84", accent="#cf8047", hi="#f0b483",
                 deep="#97501f", glow="0.55", term="#131211", term_text="#ecebe9",
                 term_muted="#8f8a84", term_line="#2a2826"),
    # Same colours as likhith.ayvid.ai: porcelain background, black ink, copper.
    # The terminal stays black, like the dark buttons on the site.
    "light": dict(bg="#f7f6f4", panel="#ffffff", line="#e6e5e2", grid="#ebe9e6",
                  text="#0a0a0a", muted="#8d8d8d", accent="#b15f2c", hi="#cf8047",
                  deep="#97501f", glow="0.22", term="#0a0a0a", term_text="#ecebe9",
                  term_muted="#8f8a84", term_line="#2a2826"),
}

# ---------------------------------------------------------------- data
HERO_LINES = [
    ("now", "Software Engineer @ Mercedes-Benz"),
    ("building", "AYVID: evidence-first financial research, ayvid.ai"),
    ("shipped", "Andon Agent: 6 Gemini agents, 0.2% unsupported claims"),
    ("leetcode", "Guardian, top 0.16% worldwide"),
]
HERO_TAGS = ["<100ms routing", "2+ PB pipelines", "30+ FPS edge ML",
             "Top 0.16%", "94.44% EEG", "Top 5 / 232"]

# The Leo constellation, placed from real star positions (RA hours, Dec degrees, magnitude).
LEO_STARS = {
    "Regulus": (10.139, 11.97, 1.4), "eta": (10.122, 16.76, 3.5), "Algieba": (10.333, 19.84, 2.0),
    "Adhafera": (10.278, 23.42, 3.4), "mu": (9.880, 26.01, 3.9), "eps": (9.764, 23.77, 3.0),
    "kappa": (9.411, 26.18, 4.5), "lambda": (9.528, 22.97, 4.3), "Zosma": (11.235, 20.52, 2.6),
    "Chertan": (11.237, 15.43, 3.3), "Denebola": (11.818, 14.57, 2.1),
}
LEO_EDGES = [("Regulus", "eta"), ("eta", "Algieba"), ("Algieba", "Adhafera"), ("Adhafera", "mu"), ("mu", "eps"),
             ("mu", "kappa"), ("kappa", "lambda"), ("lambda", "eps"), ("eta", "eps"), ("Algieba", "Zosma"),
             ("Zosma", "Chertan"), ("Chertan", "eta"), ("Zosma", "Denebola"), ("Denebola", "Chertan")]
LEO_ROUTE = ["Regulus", "eta", "Algieba", "Zosma", "Denebola", "Chertan", "eta", "eps", "lambda", "kappa", "mu",
             "Adhafera", "Algieba", "eta", "Regulus"]
LEO_LABELS = {"Regulus": (12, 18), "Denebola": (-12, 22), "Algieba": (-14, -12)}

NUMBERS = [
    ("Top 0.16%", "LeetCode Guardian", "Rated 2,547 · #1,360 of 896,435"),
    ("12 / 16,000", "Nas Daily AI Residency", "Builders picked for Dubai"),
    ("Top 5 / 232", "CBR IISc AI Challenge", "Retina as a window to brain aging"),
    ("0.2%", "Andon Agent", "Unsupported claims, down from 8.4%"),
    ("2+ PB", "IEEE DataPort", "PySpark pipelines at 99.9% uptime"),
    ("<1 ms", "AYVID kill switch", "C++ risk control, <100ms routing"),
]

TIMELINE = [  # oldest first
    ("Jun 2025", "IEEE DataPort", "Data Infrastructure Engineer", "2+ PB"),
    ("Jul 2025", "Nas Company", "Backend & AI Engineer Intern", "1 of 12"),
    ("Mar 2026", "EXO Drones", "Software Development Engineer", "<5 ms"),
    ("Apr 2026", "AYVID", "Co-founder, Lead Systems Engineer", "<100 ms"),
    ("Aug 2026", "Mercedes-Benz R&D India", "Software Engineer Apprentice", "Bengaluru"),
]

STACK = [
    ("Languages", ["C++", "Python", "Rust", "Java", "C", "SQL"]),
    ("AI & agents", ["PyTorch", "Gemini", "Google ADK", "TensorRT", "YOLOv8", "OpenCV", "SAM", "scikit-learn"]),
    ("Systems & data", ["FastAPI", "PySpark", "Kafka", "PostgreSQL", "Redis", "HPC clusters"]),
    ("Robotics", ["ROS 2", "uXRCE-DDS", "Isaac Sim", "PX4", "BehaviorTree.CPP", "Gazebo", "MuJoCo"]),
    ("Cloud & ops", ["Docker", "Kubernetes", "AWS", "Google Cloud", "Cloud Run", "GitHub Actions", "Linux"]),
]


# ---------------------------------------------------------------- helpers
def e(s):
    return escape(s, {'"': "&quot;"})


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{e(title)}">'
            f'<title>{e(title)}</title>{body}</svg>\n')


def key_anim(attr, segments, dur, base=None):
    """SMIL animate from (time_fraction, value) pairs, looping."""
    segments = sorted(segments)
    kt, vals, last = [], [], None
    for t, v in segments:
        t = min(max(t, 0.0), 1.0)
        if last is not None and t < last:
            t = last
        kt.append(f"{t:.4f}")
        vals.append(str(v))
        last = t
    if kt[0] != "0.0000":
        kt.insert(0, "0.0000"); vals.insert(0, vals[0])
    if kt[-1] != "1.0000":
        kt.append("1.0000"); vals.append(vals[-1])
    return (f'<animate attributeName="{attr}" dur="{dur}s" repeatCount="indefinite" '
            f'keyTimes="{";".join(kt)}" values="{";".join(vals)}"/>')


def chip_w(text, size=14):
    # Rough Inter widths: narrow letters count less.
    narrow = sum(1 for c in text if c in "ilIjtf.,:;!|' ()-/")
    return (len(text) - narrow) * size * 0.6 + narrow * size * 0.3


# ---------------------------------------------------------------- hero
def hero(t):
    W, H = 1280, 460
    p = []
    p.append(f'''<defs>
<pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse">
<path d="M40 0H0V40" fill="none" stroke="{t['grid']}" stroke-width="1"/></pattern>
<radialGradient id="fade" cx="35%" cy="40%" r="75%">
<stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
<radialGradient id="glow" cx="50%" cy="50%" r="50%">
<stop offset="0" stop-color="{t['accent']}" stop-opacity="{t['glow']}"/>
<stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></radialGradient>
<linearGradient id="name" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">
<stop offset="0" stop-color="{t['text']}"/><stop offset="0.42" stop-color="{t['text']}"/>
<stop offset="0.5" stop-color="{t['hi']}"/><stop offset="0.58" stop-color="{t['text']}"/>
<stop offset="1" stop-color="{t['text']}"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0;1 0" keyTimes="0;0.45;1" dur="7s" repeatCount="indefinite"/>
</linearGradient>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<filter id="blur"><feGaussianBlur stdDeviation="2.4"/></filter>
</defs>''')
    p.append('<g clip-path="url(#frame)">')
    p.append(f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#g)" mask="url(#m)">'
             f'<animate attributeName="y" values="0;40" dur="6s" repeatCount="indefinite"/></rect>')
    # drifting glows
    p.append(f'<circle cx="1040" cy="380" r="360" fill="url(#glow)">'
             f'<animate attributeName="cx" values="1040;980;1040" dur="14s" repeatCount="indefinite"/>'
             f'<animate attributeName="cy" values="380;330;380" dur="11s" repeatCount="indefinite"/></circle>')
    p.append(f'<circle cx="120" cy="-40" r="260" fill="url(#glow)" opacity="0.55">'
             f'<animate attributeName="r" values="240;290;240" dur="9s" repeatCount="indefinite"/></circle>')

    # the Leo constellation on the right: west is to the right, as on a star chart
    sc, ra0, de0 = 10.5, 10.6, 19.0  # pixels per degree, centre of the figure
    cosd = math.cos(math.radians(de0))
    star = {k: (round(1060 - (ra - ra0) * 15 * cosd * sc, 1), round(140 - (de - de0) * sc, 1), mag)
            for k, (ra, de, mag) in LEO_STARS.items()}
    p.append(f'<g stroke="{t["accent"]}" stroke-width="1.2" opacity="0.38">')
    for a, b in LEO_EDGES:
        (x1, y1, _), (x2, y2, _) = star[a], star[b]
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    p.append('</g>')
    d = "M" + " L".join(f"{star[k][0]} {star[k][1]}" for k in LEO_ROUTE)
    p.append(f'<path id="route" d="{d}" fill="none" stroke="{t["accent"]}" stroke-width="1.6" '
             f'stroke-dasharray="6 10" opacity="0.55">'
             f'<animate attributeName="stroke-dashoffset" values="0;-160" dur="4s" repeatCount="indefinite"/></path>')
    for k, (name, (x, y, mag)) in enumerate(star.items()):
        r = max(2.4, 6.2 - mag)
        delay = (k * 0.37) % 3
        p.append(f'<circle cx="{x}" cy="{y}" r="{r * 2.6:.1f}" fill="{t["accent"]}" opacity="0.12"/>'
                 f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{t["accent"]}">'
                 f'<animate attributeName="r" values="{r:.1f};{r * 1.6:.1f};{r:.1f}" dur="3s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="1;0.5;1" dur="3s" begin="{delay:.2f}s" repeatCount="indefinite"/></circle>')
    for name, (dx, dy) in LEO_LABELS.items():
        x, y, _ = star[name]
        anchor = "start" if dx > 0 else "end"
        p.append(f'<text x="{x + dx}" y="{y + dy}" text-anchor="{anchor}" font-family="{MONO}" '
                 f'font-size="12" letter-spacing="1" fill="{t["muted"]}">{name}</text>')
    zx, zy, _ = star["Zosma"]
    p.append(f'<text x="{zx}" y="{zy - 22}" text-anchor="middle" font-family="{MONO}" font-size="13" '
             f'letter-spacing="6" fill="{t["accent"]}" opacity="0.8">LEO</text>')
    for k, off in enumerate((0, 3.5)):
        p.append(f'<circle r="7" fill="{t["hi"]}" filter="url(#blur)">'
                 f'<animateMotion dur="7s" begin="{off}s" repeatCount="indefinite" rotate="auto"><mpath href="#route"/></animateMotion></circle>'
                 f'<circle r="3" fill="{t["hi"]}">'
                 f'<animateMotion dur="7s" begin="{off}s" repeatCount="indefinite"><mpath href="#route"/></animateMotion></circle>')

    # floating metric tags
    for k, tag in enumerate(HERO_TAGS):
        x = 868 + (k % 2) * 186
        y = 300 + (k // 2) * 46
        w = chip_w(tag, 15) + 28
        d0 = k * 0.6
        p.append(f'<g opacity="0.92"><animateTransform attributeName="transform" type="translate" '
                 f'values="0 0;0 -6;0 0" dur="4.8s" begin="{d0:.1f}s" repeatCount="indefinite"/>'
                 f'<rect x="{x}" y="{y}" width="{w:.0f}" height="34" rx="17" fill="{t["panel"]}" stroke="{t["line"]}"/>'
                 f'<text x="{x + w / 2:.0f}" y="{y + 22}" text-anchor="middle" font-family="{MONO}" '
                 f'font-size="15" fill="{t["muted"]}">{e(tag)}</text></g>')

    # left: kicker, name, tagline
    p.append(f'<g font-family="{MONO}" font-size="16" letter-spacing="3" fill="{t["accent"]}">'
             f'<circle cx="80" cy="83" r="5" fill="{t["accent"]}">'
             f'<animate attributeName="opacity" values="1;0.2;1" dur="1.6s" repeatCount="indefinite"/></circle>'
             f'<text x="98" y="89">SYSTEMS &amp; AI ENGINEER · FOUNDER, AYVID · BENGALURU</text></g>')
    p.append(f'<text x="72" y="178" font-family="{SANS}" font-size="80" font-weight="800" '
             f'letter-spacing="-2" fill="url(#name)" textLength="760" lengthAdjust="spacingAndGlyphs">Likhith Manjunatha</text>')
    p.append(f'<text x="74" y="234" font-family="{SANS}" font-size="33" font-weight="500" fill="{t["text"]}">'
             f'I build fast systems that hold up '
             f'<tspan fill="{t["accent"]}" font-style="italic">in production.</tspan></text>')

    # terminal with cycling, typed lines
    tx, ty, tw, th = 72, 284, 760, 136
    p.append(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="14" fill="{t["term"]}" stroke="{t["term_line"]}"/>')
    for k, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        p.append(f'<circle cx="{tx + 22 + k * 18}" cy="{ty + 20}" r="5" fill="{c}" opacity="0.85"/>')
    p.append(f'<text x="{tx + 82}" y="{ty + 25}" font-family="{MONO}" font-size="14" fill="{t["term_muted"]}">~/likhith — zsh</text>')
    p.append(f'<line x1="{tx}" y1="{ty + 40}" x2="{tx + tw}" y2="{ty + 40}" stroke="{t["term_line"]}"/>')
    CH = 10.8  # forced width per character, matches 18px monospace
    base_y = ty + 86
    n = len(HERO_LINES)
    dur = 4.0 * n
    for i, (label, line) in enumerate(HERO_LINES):
        s, en = i / n, (i + 1) / n
        type_end = s + 1.3 / dur
        text = f"{label:<9}{line}"
        width = len(text) * CH
        x0 = tx + 52
        first = i == 0
        p.append(f'<defs><clipPath id="c{i}"><rect x="{x0}" y="{base_y - 22}" height="30" width="{width if first else 0:.0f}">'
                 + key_anim("width", [(0, 0), (s, 0), (type_end, round(width)), (en, round(width))], dur)
                 + '</rect></clipPath></defs>')
        p.append(f'<g opacity="{1 if first else 0}">'
                 + key_anim("opacity", [(0, 0), (s, 0), (s + 0.001, 1), (en - 0.015, 1), (en, 0)], dur)
                 + f'<path d="M{tx + 26} {base_y - 13} l7 6.5 l-7 6.5" fill="none" stroke="{t["accent"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
                 + f'<text x="{x0}" y="{base_y}" font-family="{MONO}" font-size="18" clip-path="url(#c{i})" '
                   f'textLength="{width:.0f}" lengthAdjust="spacingAndGlyphs">'
                   f'<tspan fill="{t["accent"]}">{e(f"{label:<9}")}</tspan>'
                   f'<tspan fill="{t["term_text"]}">{e(line)}</tspan></text>'
                 + f'<rect y="{base_y - 16}" width="9" height="20" fill="{t["accent"]}" x="{x0 + (width if first else 0):.0f}">'
                 + key_anim("x", [(0, x0), (s, x0), (type_end, round(x0 + width)), (en, round(x0 + width))], dur)
                 + '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/>'
                 + '</rect></g>')
    p.append(f'<text x="{tx + 26}" y="{ty + th - 16}" font-family="{MONO}" font-size="14" fill="{t["term_muted"]}">'
             f'open to remote · likhith.ayvid.ai</text>')
    # scanline sweep
    p.append(f'<rect x="0" y="-80" width="{W}" height="80" fill="{t["accent"]}" opacity="0.035">'
             f'<animate attributeName="y" values="-80;{H}" dur="6s" repeatCount="indefinite"/></rect>')
    p.append('</g>')
    p.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="{t["line"]}"/>')
    return svg(W, H, "".join(p), "Likhith Manjunatha. Systems and AI engineer in Bengaluru. "
               "I build fast systems that hold up in production.")


# ---------------------------------------------------------------- numbers
def numbers(t):
    W, cols, tw, th, gap = 960, 3, 302, 128, 19
    rows = (len(NUMBERS) + cols - 1) // cols
    top = 96
    H = top + rows * th + (rows - 1) * gap + 24
    p = [f'''<defs><linearGradient id="sheen" x1="0" x2="1" y1="0" y2="0">
<stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/>
<stop offset="0.5" stop-color="{t['accent']}" stop-opacity="0.9"/>
<stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></linearGradient></defs>''']
    p.append(f'<text x="8" y="30" font-family="{MONO}" font-size="13" letter-spacing="3.2" fill="{t["accent"]}">BY THE NUMBERS</text>')
    p.append(f'<text x="8" y="68" font-family="{SANS}" font-size="30" font-weight="700" fill="{t["text"]}">'
             f'A few numbers I’m proud of.</text>')
    for i, (val, k, sub) in enumerate(NUMBERS):
        c, r = i % cols, i // cols
        x = 8 + c * (tw + gap)
        y = top + r * (th + gap)
        d = 0.15 * i
        p.append(f'<g>'
                 f'<animateTransform attributeName="transform" type="translate" values="0 14;0 14;0 0" keyTimes="0;{d / (d + 0.7):.3f};1" dur="{d + 0.7:.2f}s" fill="freeze"/>'
                 f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{d / (d + 0.7):.3f};1" dur="{d + 0.7:.2f}s" fill="freeze"/>'
                 f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="16" fill="{t["panel"]}" stroke="{t["line"]}"/>'
                 f'<clipPath id="t{i}"><rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="16"/></clipPath>'
                 f'<rect x="{x + 24}" y="{y}" width="120" height="2" fill="url(#sheen)" clip-path="url(#t{i})">'
                 f'<animate attributeName="x" values="{x - 120};{x + tw}" dur="3.6s" begin="{0.6 * i:.1f}s" repeatCount="indefinite"/></rect>'
                 f'<text x="{x + 26}" y="{y + 62}" font-family="{SANS}" font-size="40" font-weight="800" '
                 f'letter-spacing="-1" fill="{t["accent"]}">{e(val)}</text>'
                 f'<text x="{x + 27}" y="{y + 92}" font-family="{SANS}" font-size="16" font-weight="600" fill="{t["text"]}">{e(k)}</text>'
                 f'<text x="{x + 27}" y="{y + 114}" font-family="{SANS}" font-size="14" fill="{t["muted"]}">{e(sub)}</text>'
                 f'</g>')
    return svg(W, H, "".join(p), "By the numbers: " + "; ".join(f"{v} {k}" for v, k, _ in NUMBERS))


# ---------------------------------------------------------------- timeline
def timeline(t):
    W, H = 960, 340
    axis_y = 168
    x_start, x_end = 30, 868
    n = len(TIMELINE)
    xs = [120 + i * (820 - 120) / (n - 1) for i in range(n)]
    dur = 6.0
    p = [f'''<defs><linearGradient id="ax" x1="0" x2="1">
<stop offset="0" stop-color="{t['line']}"/><stop offset="1" stop-color="{t['accent']}"/></linearGradient>
<filter id="b"><feGaussianBlur stdDeviation="3"/></filter></defs>''']
    p.append(f'<line x1="{x_start}" y1="{axis_y}" x2="{x_end + 40}" y2="{axis_y}" stroke="url(#ax)" stroke-width="2"/>')
    p.append(f'<path d="M{x_end + 40} {axis_y - 7} L{x_end + 54} {axis_y} L{x_end + 40} {axis_y + 7}" fill="{t["accent"]}"/>')
    p.append(f'<path id="axis" d="M{x_start} {axis_y} H{x_end + 40}" fill="none"/>')
    p.append(f'<circle r="9" fill="{t["hi"]}" filter="url(#b)"><animateMotion dur="{dur}s" repeatCount="indefinite"><mpath href="#axis"/></animateMotion></circle>')
    p.append(f'<circle r="3.5" fill="{t["hi"]}"><animateMotion dur="{dur}s" repeatCount="indefinite"><mpath href="#axis"/></animateMotion></circle>')
    span = x_end + 40 - x_start
    for i, (when, org, role, metric) in enumerate(TIMELINE):
        x = xs[i]
        f = (x - x_start) / span
        last = i == n - 1
        up = i % 2 == 0
        # node lights up as the pulse passes
        p.append(f'<circle cx="{x:.0f}" cy="{axis_y}" r="15" fill="none" stroke="{t["accent"]}" stroke-width="1.5" opacity="0">'
                 + key_anim("opacity", [(0, 0), (f - 0.01, 0), (f, 0.9), (f + 0.22, 0)], dur)
                 + key_anim("r", [(0, 8), (f - 0.01, 8), (f + 0.22, 24)], dur) + '</circle>')
        p.append(f'<circle cx="{x:.0f}" cy="{axis_y}" r="8" fill="{t["bg"]}" stroke="{t["accent"]}" stroke-width="2.5"/>')
        p.append(f'<circle cx="{x:.0f}" cy="{axis_y}" r="3.5" fill="{t["accent"] if last else t["muted"]}">'
                 + (f'<animate attributeName="opacity" values="1;0.2;1" dur="1.4s" repeatCount="indefinite"/>' if last else '')
                 + '</circle>')
        stem_to = axis_y - 30 if up else axis_y + 30
        p.append(f'<line x1="{x:.0f}" y1="{axis_y + (-10 if up else 10)}" x2="{x:.0f}" y2="{stem_to}" stroke="{t["line"]}" stroke-width="1.5"/>')
        if up:
            yd, yo, yr = axis_y - 124, axis_y - 98, axis_y - 76
            ym = axis_y - 40
        else:
            yd, yo, yr = axis_y + 60, axis_y + 86, axis_y + 108
            ym = axis_y + 138
        p.append(f'<text x="{x:.0f}" y="{yd}" text-anchor="middle" font-family="{MONO}" font-size="12.5" letter-spacing="1.5" fill="{t["accent"]}">{e(when.upper())}{" → NOW" if last else ""}</text>')
        p.append(f'<text x="{x:.0f}" y="{yo}" text-anchor="middle" font-family="{SANS}" font-size="18" font-weight="700" fill="{t["text"]}">{e(org)}</text>')
        p.append(f'<text x="{x:.0f}" y="{yr}" text-anchor="middle" font-family="{SANS}" font-size="13.5" fill="{t["muted"]}">{e(role)}</text>')
        mw = chip_w(metric, 12) + 22
        p.append(f'<rect x="{x - mw / 2:.0f}" y="{ym - 15}" width="{mw:.0f}" height="22" rx="11" fill="{t["panel"]}" stroke="{t["line"]}"/>'
                 f'<text x="{x:.0f}" y="{ym}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{t["accent"]}">{e(metric)}</text>')
    return svg(W, H, "".join(p), "Experience timeline: " + "; ".join(f"{w} {o}, {r}" for w, o, r, _ in TIMELINE))


# ---------------------------------------------------------------- stack
def stack(t):
    W = 960
    p = []
    total = sum(len(items) for _, items in STACK)
    dur = total * 0.35
    k, y = 0, 8
    for r, (label, items) in enumerate(STACK):
        p.append(f'<text x="8" y="{y + 16}" font-family="{MONO}" font-size="14" letter-spacing="2.5" fill="{t["accent"]}">{e(label.upper())}</text>')
        y += 28
        x = 8
        for it in items:
            w = chip_w(it, 16) + 34
            if x + w > W - 8:
                x, y = 8, y + 48
            f = k / total
            p.append(f'<g><rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="38" rx="19" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1.2">'
                     + key_anim("stroke", [(0, t["line"]), (f, t["line"]), (f + 0.001, t["accent"]), (f + 0.08, t["line"])], dur)
                     + '</rect>'
                     f'<text x="{x + w / 2:.0f}" y="{y + 25}" text-anchor="middle" font-family="{SANS}" font-size="16" font-weight="500" fill="{t["text"]}">{e(it)}</text></g>')
            x += w + 10
            k += 1
        y += 62
    H = y - 10
    return svg(W, H, "".join(p), "Tech stack: " + "; ".join(f"{l}: {', '.join(i)}" for l, i in STACK))


# ---------------------------------------------------------------- footer
def footer(t):
    W, H = 960, 220
    # oscilloscope-style signal: a few path frames that morph into each other
    def wave(phase, amp):
        import math
        pts = []
        for x in range(0, W + 1, 12):
            env = math.sin(math.pi * x / W)
            y = 150 + amp * env * math.sin(x / 36 + phase) * math.cos(x / 130 - phase / 2)
            pts.append(f"{x} {y:.1f}")
        return "M" + " L".join(pts)
    frames = [wave(ph, a) for ph, a in ((0, 26), (1.6, 34), (3.2, 20), (4.8, 32), (6.283, 26))]
    p = [f'<path d="{frames[0]}" fill="none" stroke="{t["accent"]}" stroke-width="2" opacity="0.8">'
         f'<animate attributeName="d" dur="8s" repeatCount="indefinite" values="{";".join(frames)}"/></path>',
         f'<path d="{frames[2]}" fill="none" stroke="{t["line"]}" stroke-width="1.5">'
         f'<animate attributeName="d" dur="11s" repeatCount="indefinite" values="{";".join(reversed(frames))}"/></path>']
    p.append(f'<text x="{W / 2}" y="62" text-anchor="middle" font-family="{SANS}" font-size="36" font-weight="800" letter-spacing="-0.5" fill="{t["text"]}">Working on something hard?</text>')
    p.append(f'<text x="{W / 2}" y="98" text-anchor="middle" font-family="{SANS}" font-size="19" fill="{t["muted"]}">'
             f'I’d like to hear about it. <tspan fill="{t["line"]}">·</tspan> <tspan fill="{t["accent"]}" font-family="{MONO}">likhith@ayvid.ai</tspan></text>')
    return svg(W, H, "".join(p), "Working on something hard? I'd like to hear about it. likhith@ayvid.ai")


def main():
    OUT.mkdir(exist_ok=True)
    for name, fn in (("hero", hero), ("numbers", numbers), ("timeline", timeline),
                     ("stack", stack), ("footer", footer)):
        for theme, t in THEMES.items():
            path = OUT / f"{name}-{theme}.svg"
            path.write_text(fn(t), encoding="utf-8")
            print(f"wrote {path.relative_to(OUT.parent)} ({path.stat().st_size // 1024 + 1} KB)")


if __name__ == "__main__":
    main()
