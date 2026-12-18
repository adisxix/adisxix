#!/usr/bin/env python3
"""
generate_badge_cards.py
Generates clean strip-header SVG cards (without macOS window dots)
for Tech Stack, Connect with Me, Socials, and Profile Views.
- Adds curved edges (rx=6) to every badge.
- Also generates clickable vertical SVG slices for Connect with Me and Socials
  so each badge links directly to its own URL inside GitHub README.md.
"""

import base64
import html
import json
import math
import re
import sys
import textwrap
from pathlib import Path
import requests

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"
SLICES_DIR = ASSETS_DIR / "slices"
CACHE_PATH = DATA_DIR / "badges_cache.json"

CARD_WIDTH = 890
HEADER_HEIGHT = 36
PAD_X = 20
PAD_Y = 20
GAP_X = 8
GAP_Y = 8
BADGE_RADIUS = 6

CARDS = [
    {
        "filename": "languages-card.svg",
        "title": "🔤  Languages",
        "filter_id": "subtleGlowLangs",
        "badges": [
            ("Python", "https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54", None),
            ("Java", "https://img.shields.io/badge/java-%23ED8B00.svg?style=for-the-badge&logo=openjdk&logoColor=white", None),
            ("JavaScript", "https://img.shields.io/badge/javascript-%23323330.svg?style=for-the-badge&logo=javascript&logoColor=%23F7DF1E", None),
            ("SQL", "https://img.shields.io/badge/SQL-00758F?style=for-the-badge&logo=mysql&logoColor=white", None),
        ],
    },
    {
        "filename": "frontend-card.svg",
        "title": "🎨  Frontend",
        "filter_id": "subtleGlowFrontend",
        "badges": [
            ("HTML5", "https://img.shields.io/badge/html5-%23E34F26.svg?style=for-the-badge&logo=html5&logoColor=white", None),
            ("CSS3", "https://img.shields.io/badge/css3-%231572B6.svg?style=for-the-badge&logo=css3&logoColor=white", None),
            ("React", "https://img.shields.io/badge/react-%2320232a.svg?style=for-the-badge&logo=react&logoColor=%2361DAFB", None),
            ("Redux", "https://img.shields.io/badge/redux-%23593d88.svg?style=for-the-badge&logo=redux&logoColor=white", None),
            ("TailwindCSS", "https://img.shields.io/badge/tailwindcss-%2338B2AC.svg?style=for-the-badge&logo=tailwind-css&logoColor=white", None),
            ("shadcn/ui", "https://img.shields.io/badge/shadcn%2Fui-000000?style=for-the-badge&logo=shadcnui&logoColor=white", None),
            ("Magic UI", "https://img.shields.io/badge/Magic%20UI-000000?style=for-the-badge&logo=magic&logoColor=white", None),
            ("Vite", "https://img.shields.io/badge/vite-%23646CFF.svg?style=for-the-badge&logo=vite&logoColor=white", None),
        ],
    },
    {
        "filename": "backend-card.svg",
        "title": "⚙️  Backend",
        "filter_id": "subtleGlowBackend",
        "badges": [
            ("NodeJS", "https://img.shields.io/badge/node.js-6DA55F?style=for-the-badge&logo=node.js&logoColor=white", None),
            ("Express.js", "https://img.shields.io/badge/express.js-%23404d59.svg?style=for-the-badge&logo=express&logoColor=%2361DAFB", None),
            ("MySQL", "https://img.shields.io/badge/mysql-4479A1.svg?style=for-the-badge&logo=mysql&logoColor=white", None),
            ("Supabase", "https://img.shields.io/badge/Supabase-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white", None),
            ("Clerk", "https://img.shields.io/badge/Clerk-6C47FF?style=for-the-badge&logo=clerk&logoColor=white", None),
        ],
    },
    {
        "filename": "tools-card.svg",
        "title": "🛠️  Tools",
        "filter_id": "subtleGlowTools",
        "badges": [
            ("Git", "https://img.shields.io/badge/git-%23F05033.svg?style=for-the-badge&logo=git&logoColor=white", None),
            ("GitHub Actions", "https://img.shields.io/badge/github%20actions-%232671E5.svg?style=for-the-badge&logo=githubactions&logoColor=white", None),
            ("Vercel", "https://img.shields.io/badge/vercel-%23000000.svg?style=for-the-badge&logo=vercel&logoColor=white", None),
            ("Render", "https://img.shields.io/badge/Render-46E3B7.svg?style=for-the-badge&logo=render&logoColor=white", None),
            ("Figma", "https://img.shields.io/badge/figma-%23F24E1E.svg?style=for-the-badge&logo=figma&logoColor=white", None),
            ("Canva", "https://img.shields.io/badge/Canva-%2300C4CC.svg?style=for-the-badge&logo=Canva&logoColor=white", None),
            ("Prettier", "https://img.shields.io/badge/prettier-%23F7B93E.svg?style=for-the-badge&logo=prettier&logoColor=black", None),
            ("Notion", "https://img.shields.io/badge/Notion-%23000000.svg?style=for-the-badge&logo=notion&logoColor=white", None),
            ("PowerShell", "https://img.shields.io/badge/PowerShell-%235391FE.svg?style=for-the-badge&logo=powershell&logoColor=white", None),
            ("Bash", "https://img.shields.io/badge/bash-%23121011.svg?style=for-the-badge&logo=gnu-bash&logoColor=white", None),
        ],
    },
    {
        "filename": "connect-card.svg",
        "slice_prefix": "connect",
        "title": "🤝  CONNECT WITH ME",
        "filter_id": "subtleGlowConnect",
        "badges": [
            ("LinkedIn", "https://img.shields.io/badge/LinkedIn-%230077B5.svg?style=for-the-badge&logo=linkedin&logoColor=white", "https://linkedin.com/in/adisxix"),
            ("GitHub", "https://img.shields.io/badge/GitHub-181717.svg?style=for-the-badge&logo=github&logoColor=white", "https://github.com/adisxix"),
            ("Email", "https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white", "mailto:adsharma.1953@gmail.com"),
            ("WhatsApp", "https://img.shields.io/badge/WhatsApp-25D366?style=for-the-badge&logo=whatsapp&logoColor=white", "https://wa.me/918882939119"),
        ],
    },
    {
        "filename": "socials-card.svg",
        "slice_prefix": "socials",
        "title": "🌐  SOCIALS",
        "filter_id": "subtleGlowSocials",
        "badges": [
            ("Instagram", "https://img.shields.io/badge/Instagram-%23E4405F.svg?style=for-the-badge&logo=Instagram&logoColor=white", "https://instagram.com/adisxix"),
            ("Telegram", "https://img.shields.io/badge/Telegram-26A6E1?style=for-the-badge&logo=telegram&logoColor=white", "https://t.me/adshxix"),
            ("Snapchat", "https://img.shields.io/badge/Snapchat-%23FFFC00.svg?style=for-the-badge&logo=snapchat&logoColor=black", "https://www.snapchat.com/add/adixix"),
            ("Pinterest", "https://img.shields.io/badge/Pinterest-%23E60023.svg?style=for-the-badge&logo=Pinterest&logoColor=white", "https://in.pinterest.com/adishxix/"),
            ("Spotify", "https://img.shields.io/badge/Spotify-1ED760?style=for-the-badge&logo=spotify&logoColor=white", "https://open.spotify.com/user/pt7tg0xxt5cmo96serlahnc0c?si=3bd8d519255e4c6f"),
        ],
    },
    {
        "filename": "profile-views-card.svg",
        "title": "👀  PROFILE VIEWS",
        "filter_id": "subtleGlowViews",
        "badges": [
            ("Profile Views", "https://komarev.com/ghpvc/?username=adisxix&color=brightgreen&style=for-the-badge", None),
        ],
    },
]


def load_cache():
    if CACHE_PATH.exists():
        try:
            with open(CACHE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_cache(cache):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2)


def fetch_badge_svg(session, url, cache):
    if url in cache:
        return cache[url]
    try:
        res = session.get(url, timeout=15)
        if res.ok and "<svg" in res.text:
            cache[url] = res.text
            return res.text
        print(f"Warning: Failed fetching badge {url}: {res.status_code}")
    except Exception as e:
        print(f"Warning: Error fetching badge {url}: {e}")
    return None


def inline_data_uri_icons(svg_text, prefix):
    """Replace embedded base64 data:image/svg+xml <image> tags with inline nested <svg>."""
    pattern = re.compile(
        r'<image\s+([^>]*?)href="data:image/svg\+xml;base64,([^"]+)"([^>]*?)/?>'
    )

    def repl(match):
        attrs = (match.group(1) + " " + match.group(3)).strip()
        b64 = match.group(2)
        try:
            icon_svg = base64.b64decode(b64).decode("utf-8")
            x = re.search(r'x="([^"]+)"', attrs)
            y = re.search(r'y="([^"]+)"', attrs)
            w = re.search(r'width="([^"]+)"', attrs)
            h = re.search(r'height="([^"]+)"', attrs)
            vb = re.search(r'viewBox="([^"]+)"', icon_svg)
            fill = re.search(r'fill="([^"]+)"', icon_svg)
            inner_match = re.search(r'<svg[^>]*>(.*)</svg>', icon_svg, re.DOTALL)
            if not inner_match:
                return match.group(0)
            inner = re.sub(r'<title>.*?</title>', '', inner_match.group(1), flags=re.DOTALL)
            pos_attrs = []
            if x:
                pos_attrs.append(f'x="{x.group(1)}"')
            if y:
                pos_attrs.append(f'y="{y.group(1)}"')
            if w:
                pos_attrs.append(f'width="{w.group(1)}"')
            if h:
                pos_attrs.append(f'height="{h.group(1)}"')
            if vb:
                pos_attrs.append(f'viewBox="{vb.group(1)}"')
            if fill:
                pos_attrs.append(f'fill="{fill.group(1)}"')
            return f'<svg {" ".join(pos_attrs)}>{inner}</svg>'
        except Exception:
            return match.group(0)

    out = pattern.sub(repl, svg_text)
    ids = set(re.findall(r'\bid="([^"]+)"', out))
    for old_id in ids:
        new_id = f"{prefix}_{old_id}"
        out = out.replace(f'id="{old_id}"', f'id="{new_id}"')
        out = out.replace(f"url(#{old_id})", f"url(#{new_id})")
    return out


def parse_badge_dimensions(svg_text):
    w_match = re.search(r'<svg[^>]*\bwidth="([0-9.]+)"', svg_text)
    h_match = re.search(r'<svg[^>]*\bheight="([0-9.]+)"', svg_text)
    width = float(w_match.group(1)) if w_match else 90.0
    height = float(h_match.group(1)) if h_match else 28.0
    return width, height


def wrap_rounded_badge(svg_text, x, y, bw, bh, clip_id, href=None):
    positioned = re.sub(
        r'<svg\s+',
        f'<svg x="{x:.2f}" y="{y:.2f}" ',
        svg_text,
        count=1,
    )
    clip_def = (
        f'<clipPath id="{clip_id}">'
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="{BADGE_RADIUS}" ry="{BADGE_RADIUS}" />'
        f'</clipPath>'
    )
    clipped = f'<g clip-path="url(#{clip_id})">{positioned}</g>'
    if href:
        safe_href = html.escape(href, quote=True)
        clipped = f'<a href="{safe_href}" target="_blank">{clipped}</a>'
    return clip_def, clipped


def build_card_svg(card, session, cache):
    max_content_x = CARD_WIDTH - PAD_X
    clip_defs = []
    placed = []
    badge_boxes = []

    cur_x = float(PAD_X)
    cur_y = float(HEADER_HEIGHT + PAD_Y)
    row_height = 28.0

    slice_prefix = card.get("slice_prefix")

    for idx, (label, url, link) in enumerate(card["badges"]):
        raw_svg = fetch_badge_svg(session, url, cache)
        if not raw_svg:
            continue
        bw, bh = parse_badge_dimensions(raw_svg)
        if cur_x > PAD_X and cur_x + bw > max_content_x:
            cur_x = float(PAD_X)
            cur_y += row_height + GAP_Y

        clean_svg = inline_data_uri_icons(raw_svg, f"{card['filter_id']}_{idx}")
        clip_id = f"{card['filter_id']}_clip_{idx}"
        clip_def, badge_xml = wrap_rounded_badge(clean_svg, cur_x, cur_y, bw, bh, clip_id, href=link)
        clip_defs.append(clip_def)
        placed.append(badge_xml)
        badge_boxes.append({"label": label, "x": cur_x, "w": bw, "href": link})
        cur_x += bw + GAP_X
        row_height = max(row_height, bh)

    # If generating clickable vertical slices, snap badge spacing cleanly to integer percentages of CARD_WIDTH
    card_height = int(round(cur_y + row_height + PAD_Y))
    if slice_prefix and badge_boxes:
        return build_sliced_card(card, session, cache, badge_boxes, card_height)

    title = html.escape(card["title"])
    filter_id = card["filter_id"]
    clips_xml = "\n    ".join(clip_defs)
    badges_xml = "\n  ".join(placed)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CARD_WIDTH} {card_height}" width="{CARD_WIDTH}" height="{card_height}">
  <defs>
    <filter id="{filter_id}" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="#000000" flood-opacity="0.5"/>
    </filter>
    {clips_xml}
  </defs>

  <style>
    .terminal-bg {{
      fill: #0D1117;
      stroke: #30363D;
      stroke-width: 1.5;
      rx: 10px;
    }}
    .terminal-header {{
      fill: #161B22;
      stroke: #30363D;
      stroke-width: 1;
    }}
    .card-title {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 13px;
      font-weight: 700;
      fill: #F0F6FC;
    }}
  </style>

  <!-- Container -->
  <rect x="1" y="1" width="{CARD_WIDTH - 2}" height="{card_height - 2}" class="terminal-bg" filter="url(#{filter_id})" />

  <!-- Top Strip Header (no window buttons) -->
  <path d="M 1 11 A 10 10 0 0 1 11 1 L {CARD_WIDTH - 11} 1 A 10 10 0 0 1 {CARD_WIDTH - 1} 11 L {CARD_WIDTH - 1} {HEADER_HEIGHT} L 1 {HEADER_HEIGHT} Z" class="terminal-header" />

  <!-- Section Title -->
  <text x="18" y="23" class="card-title">{title}</text>

  <!-- Badges -->
  {badges_xml}
</svg>
"""
    return svg, None


def build_sliced_card(card, session, cache, initial_boxes, card_height):
    """Align each badge inside an exact integer-percentage column slice so the full card
    renders flush side-by-side with zero vertical seam and every badge is its own clickable link."""
    slice_prefix = card["slice_prefix"]
    unit = CARD_WIDTH / 100.0  # 8.9 SVG units per 1%
    slices_meta = []
    clip_defs = []
    placed = []

    # Calculate integer-percent column widths that tightly fit each badge (with >= 8px gap)
    start_pct = 0
    # Left outer padding included inside first slice (so x=0..PAD_X is clean)
    for idx, (label, url, link) in enumerate(card["badges"]):
        raw_svg = fetch_badge_svg(session, url, cache)
        bw, bh = parse_badge_dimensions(raw_svg)
        if idx == 0:
            needed_px = PAD_X + bw + (GAP_X / 2.0)
            pct = math.ceil(needed_px / unit)
            bx = float(PAD_X)
        else:
            needed_px = bw + GAP_X
            pct = math.ceil(needed_px / unit)
            # Center badge horizontally inside its column slice for balanced gaps
            slice_px = pct * unit
            bx = (start_pct * unit) + (slice_px - bw) / 2.0

        by = float(HEADER_HEIGHT + PAD_Y)
        clean_svg = inline_data_uri_icons(raw_svg, f"{card['filter_id']}_{idx}")
        clip_id = f"{card['filter_id']}_clip_{idx}"
        clip_def, badge_xml = wrap_rounded_badge(clean_svg, bx, by, bw, bh, clip_id, href=link)
        clip_defs.append(clip_def)
        placed.append(badge_xml)

        slices_meta.append({
            "index": idx,
            "label": label,
            "href": link,
            "start_pct": start_pct,
            "pct": pct,
        })
        start_pct += pct

    # Trailing filler slice completes 100%
    rem_pct = 100 - start_pct
    if rem_pct > 0:
        slices_meta.append({
            "index": len(slices_meta),
            "label": "",
            "href": None,
            "start_pct": start_pct,
            "pct": rem_pct,
        })

    title = html.escape(card["title"])
    filter_id = card["filter_id"]
    clips_xml = "\n    ".join(clip_defs)
    badges_xml = "\n  ".join(placed)

    # Full master SVG (drop-shadow omitted on slices so slice boundaries stay 100% seamless)
    master_inner = f"""  <defs>
    {clips_xml}
  </defs>

  <style>
    .terminal-bg {{
      fill: #0D1117;
      stroke: #30363D;
      stroke-width: 1.5;
      rx: 10px;
    }}
    .terminal-header {{
      fill: #161B22;
      stroke: #30363D;
      stroke-width: 1;
    }}
    .card-title {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 13px;
      font-weight: 700;
      fill: #F0F6FC;
    }}
  </style>

  <!-- Container -->
  <rect x="1" y="1" width="{CARD_WIDTH - 2}" height="{card_height - 2}" class="terminal-bg" />

  <!-- Top Strip Header (no window buttons) -->
  <path d="M 1 11 A 10 10 0 0 1 11 1 L {CARD_WIDTH - 11} 1 A 10 10 0 0 1 {CARD_WIDTH - 1} 11 L {CARD_WIDTH - 1} {HEADER_HEIGHT} L 1 {HEADER_HEIGHT} Z" class="terminal-header" />

  <!-- Section Title -->
  <text x="18" y="23" class="card-title">{title}</text>

  <!-- Badges -->
  {badges_xml}"""

    full_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CARD_WIDTH} {card_height}" width="{CARD_WIDTH}" height="{card_height}">
{master_inner}
</svg>
"""

    SLICES_DIR.mkdir(parents=True, exist_ok=True)
    # Remove any old slices for this prefix
    for old_file in SLICES_DIR.glob(f"{slice_prefix}-*.svg"):
        old_file.unlink()

    slice_outputs = []
    for s in slices_meta:
        sx = round(s["start_pct"] * unit, 4)
        sw = round(s["pct"] * unit, 4)
        slice_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="{sx} 0 {sw} {card_height}" width="{sw}" height="{card_height}" preserveAspectRatio="none">
{master_inner}
</svg>
"""
        fname = f"{slice_prefix}-{s['index']}.svg"
        out_path = SLICES_DIR / fname
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(slice_svg)
        slice_outputs.append({
            "file": f"./assets/slices/{fname}",
            "pct": s["pct"],
            "label": s["label"],
            "href": s["href"],
        })

    return full_svg, slice_outputs


def build_about_card(session, cache):
    """Build the About Me strip-header SVG card with wrapped bio text and
    clickable vertical slices for Resume and Portfolio badges."""
    filter_id = "subtleGlowAbout"
    about_text = (
        "I'm a full-stack developer who loves building clean, scalable web applications, "
        "from pixel-perfect frontends to robust backends. I enjoy turning real-world problems "
        "into fast, user-friendly products, and I'm always learning, refining my skills across "
        "the entire web stack with a focus on performance and user experience. Ask me about "
        "full-stack engineering, web development, or anything JavaScript."
    )
    lines = textwrap.wrap(about_text, width=136)
    text_y_start = HEADER_HEIGHT + 28
    line_step = 21
    text_xml_parts = []
    for i, ln in enumerate(lines):
        y = text_y_start + i * line_step
        text_xml_parts.append(f'<text x="{PAD_X}" y="{y}" class="about-text">{html.escape(ln)}</text>')
    text_xml = "\n  ".join(text_xml_parts)

    badge_y = text_y_start + (len(lines) - 1) * line_step + 22
    badges_spec = [
        (
            "Resume",
            "https://img.shields.io/badge/Resume-F7DF1E?style=for-the-badge&logo=googledrive&logoColor=black",
            "https://drive.google.com/file/d/1Ee8uVJ8CyDgtfHK8PVWmdAEasCRadpHT/view?usp=drive_link",
        ),
        (
            "Portfolio",
            "https://img.shields.io/badge/Portfolio-000000?style=for-the-badge&logo=vercel&logoColor=white",
            "https://adisxix.vercel.app/",
        ),
    ]

    unit = CARD_WIDTH / 100.0
    start_pct = 0
    clip_defs = []
    placed = []
    slices_meta = []
    row_height = 28.0

    for idx, (label, url, link) in enumerate(badges_spec):
        raw_svg = fetch_badge_svg(session, url, cache)
        if not raw_svg:
            continue
        bw, bh = parse_badge_dimensions(raw_svg)
        row_height = max(row_height, bh)
        if idx == 0:
            pct = math.ceil((PAD_X + bw + GAP_X / 2.0) / unit)
            bx = float(PAD_X)
        else:
            pct = math.ceil((bw + GAP_X) / unit)
            bx = (start_pct * unit) + (pct * unit - bw) / 2.0
        clean_svg = inline_data_uri_icons(raw_svg, f"{filter_id}_{idx}")
        clip_def, badge_xml = wrap_rounded_badge(
            clean_svg, bx, float(badge_y), bw, bh, f"{filter_id}_clip_{idx}", href=link
        )
        clip_defs.append(clip_def)
        placed.append(badge_xml)
        slices_meta.append({"index": idx, "label": label, "href": link, "start_pct": start_pct, "pct": pct})
        start_pct += pct

    rem_pct = 100 - start_pct
    if rem_pct > 0:
        slices_meta.append({"index": len(slices_meta), "label": "", "href": None, "start_pct": start_pct, "pct": rem_pct})

    card_height = int(round(badge_y + row_height + PAD_Y))
    clips_xml = "\n    ".join(clip_defs)
    badges_xml = "\n  ".join(placed)

    master_inner = f"""  <defs>
    {clips_xml}
  </defs>

  <style>
    .terminal-bg {{
      fill: #0D1117;
      stroke: #30363D;
      stroke-width: 1.5;
      rx: 10px;
    }}
    .terminal-header {{
      fill: #161B22;
      stroke: #30363D;
      stroke-width: 1;
    }}
    .card-title {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 13px;
      font-weight: 700;
      fill: #F0F6FC;
    }}
    .about-text {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 13.5px;
      font-weight: 400;
      fill: #C9D1D9;
    }}
  </style>

  <!-- Container -->
  <rect x="1" y="1" width="{CARD_WIDTH - 2}" height="{card_height - 2}" class="terminal-bg" />

  <!-- Top Strip Header (no window buttons) -->
  <path d="M 1 11 A 10 10 0 0 1 11 1 L {CARD_WIDTH - 11} 1 A 10 10 0 0 1 {CARD_WIDTH - 1} 11 L {CARD_WIDTH - 1} {HEADER_HEIGHT} L 1 {HEADER_HEIGHT} Z" class="terminal-header" />

  <!-- Bio Text -->
  {text_xml}

  <!-- Action Badges -->
  {badges_xml}"""

    full_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CARD_WIDTH} {card_height}" width="{CARD_WIDTH}" height="{card_height}">
{master_inner}
</svg>
"""

    SLICES_DIR.mkdir(parents=True, exist_ok=True)
    for old_file in SLICES_DIR.glob("about-*.svg"):
        old_file.unlink()

    slice_outputs = []
    for s in slices_meta:
        sx = round(s["start_pct"] * unit, 4)
        sw = round(s["pct"] * unit, 4)
        slice_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="{sx} 0 {sw} {card_height}" width="{sw}" height="{card_height}" preserveAspectRatio="none">
{master_inner}
</svg>
"""
        fname = f"about-{s['index']}.svg"
        with open(SLICES_DIR / fname, "w", encoding="utf-8") as f:
            f.write(slice_svg)
        slice_outputs.append({
            "file": f"./assets/slices/{fname}",
            "pct": s["pct"],
            "label": s["label"],
            "href": s["href"],
        })

    return full_svg, slice_outputs


def main():
    print("Generating section badge cards...")
    cache = load_cache()
    session = requests.Session()
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    about_svg, about_slices = build_about_card(session, cache)
    about_path = ASSETS_DIR / "about-card.svg"
    with open(about_path, "w", encoding="utf-8") as f:
        f.write(about_svg)
    print(f"✓ Saved {about_path}")
    about_html = "".join(
        f'<a href="{s["href"]}"><img src="{s["file"]}" width="{s["pct"]}%" alt="{s["label"]}" /></a>'
        if s["href"]
        else f'<img src="{s["file"]}" width="{s["pct"]}%" alt="" />'
        for s in about_slices
    )
    print(f"  SLICE HTML (about): {about_html}")

    for card in CARDS:
        svg_content, slices = build_card_svg(card, session, cache)
        out_path = ASSETS_DIR / card["filename"]
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg_content)
        print(f"✓ Saved {out_path}")
        if slices:
            snippet_parts = []
            for s in slices:
                if s["href"]:
                    snippet_parts.append(
                        f'<a href="{s["href"]}"><img src="{s["file"]}" width="{s["pct"]}%" alt="{s["label"]}" /></a>'
                    )
                else:
                    snippet_parts.append(
                        f'<img src="{s["file"]}" width="{s["pct"]}%" alt="" />'
                    )
            print(f"  SLICE HTML ({card['slice_prefix']}): " + "".join(snippet_parts))

    save_cache(cache)


if __name__ == "__main__":
    main()
