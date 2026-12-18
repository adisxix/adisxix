#!/usr/bin/env python3
"""
generate_hero.py
Generates the dark-terminal Hero SVG banner for the top of the GitHub profile,
with an upper-body portrait on the right (no ring, no dots), role subtitle (no bolt),
location text, and a pure-CSS ticking day/date/time IST clock including seconds.
"""

import base64
import html
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "config" / "profile.json"
ASSETS_DIR = ROOT_DIR / "assets"
AVATAR_PATH = ASSETS_DIR / "avatar.jpg"
HERO_SVG_OUT = ASSETS_DIR / "hero.svg"

IST = timezone(timedelta(hours=5, minutes=30))


def load_config():
    if not CONFIG_PATH.exists():
        return {
            "identity": {
                "name": "Aditya Sharma",
                "username": "adisxix",
                "role": "Software Engineer | Full Stack Developer",
                "location": "New Delhi, India",
            }
        }
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_avatar_data_uri():
    if AVATAR_PATH.exists():
        raw = AVATAR_PATH.read_bytes()
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    return ""


def build_ticking_clock(start_x, baseline_y, now_ist):
    """Build pure-CSS ticking HH:MM:SS AM/PM IST clock elements synced to now_ist."""
    total_sec = now_ist.hour * 3600 + now_ist.minute * 60 + now_ist.second
    char_w = 7.0  # crisp monospace slot width at 12px

    css_rules = []
    elems = []

    # Hours + AM/PM (24-hour cycle: 86400s)
    for i in range(24):
        h12 = (i % 12) or 12
        ampm = "AM" if i < 12 else "PM"
        delay = -((total_sec - i * 3600) % 86400)
        css_rules.append(f".ck-h{i} {{ animation: ck24 86400s step-end {delay}s infinite; }}")
        elems.append(f'<text class="ck ck-h{i}" x="0" y="0">{h12:02d}</text>')
        elems.append(f'<text class="ck ck-h{i}" x="{char_w * 8.6:.1f}" y="0">{ampm} IST</text>')

    # Minute tens (0..5, 3600s cycle)
    for i in range(6):
        delay = -((total_sec - i * 600) % 3600)
        css_rules.append(f".ck-mt{i} {{ animation: ck6 3600s step-end {delay}s infinite; }}")
        elems.append(f'<text class="ck ck-mt{i}" x="{char_w * 2.8:.1f}" y="0">{i}</text>')

    # Minute ones (0..9, 600s cycle)
    for i in range(10):
        delay = -((total_sec - i * 60) % 600)
        css_rules.append(f".ck-mo{i} {{ animation: ck10 600s step-end {delay}s infinite; }}")
        elems.append(f'<text class="ck ck-mo{i}" x="{char_w * 3.8:.1f}" y="0">{i}</text>')

    # Second tens (0..5, 60s cycle)
    for i in range(6):
        delay = -((total_sec - i * 10) % 60)
        css_rules.append(f".ck-st{i} {{ animation: ck6 60s step-end {delay}s infinite; }}")
        elems.append(f'<text class="ck ck-st{i}" x="{char_w * 5.6:.1f}" y="0">{i}</text>')

    # Second ones (0..9, 10s cycle)
    for i in range(10):
        delay = -((total_sec - i) % 10)
        css_rules.append(f".ck-so{i} {{ animation: ck10 10s step-end {delay}s infinite; }}")
        elems.append(f'<text class="ck ck-so{i}" x="{char_w * 6.6:.1f}" y="0">{i}</text>')

    # Colons (static crisp separators)
    elems.append(f'<text class="ck-static" x="{char_w * 2.0:.1f}" y="0">:</text>')
    elems.append(f'<text class="ck-static" x="{char_w * 4.8:.1f}" y="0">:</text>')

    clock_group = f'<g transform="translate({start_x:.1f}, {baseline_y:.1f})">\n    ' + "\n    ".join(elems) + "\n  </g>"
    return "\n    ".join(css_rules), clock_group


def build_hero_svg(config):
    card_width = 890
    card_height = 172

    identity = config.get("identity", {})
    name = html.escape(identity.get("name", "Aditya Sharma").upper())
    role = html.escape(identity.get("role", "Software Engineer | Full Stack Developer").upper())
    location = html.escape(identity.get("location", "New Delhi, India"))
    avatar_uri = load_avatar_data_uri()

    now_ist = datetime.now(IST)
    date_label = now_ist.strftime("%A, %b %d, %Y")
    prefix_text = f"{location} · {date_label} · "
    # Approximate advance width at 12px monospace (~6.45px avg in Consolas/SF Mono)
    clock_x = 32.0 + len(prefix_text) * 6.65
    clock_css, clock_xml = build_ticking_clock(clock_x, 140.0, now_ist)

    # Clean circular upper-body photo on right (no ring, no dots)
    avatar_r = 55
    avatar_cx = card_width - 28 - avatar_r
    avatar_cy = 36 + (card_height - 36) / 2.0
    img_size = avatar_r * 2
    img_x = avatar_cx - avatar_r
    img_y = avatar_cy - avatar_r

    avatar_xml = ""
    if avatar_uri:
        avatar_xml = f"""
  <!-- Circular Upper-Body Photo on Right (no ring, no dots) -->
  <image href="{avatar_uri}" x="{img_x:.1f}" y="{img_y:.1f}" width="{img_size}" height="{img_size}" preserveAspectRatio="xMidYMin slice" clip-path="url(#avatarClip)" />"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {card_width} {card_height}" width="{card_width}" height="{card_height}">
  <defs>
    <linearGradient id="heroTitleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#58A6FF" />
      <stop offset="50%" stop-color="#79C0FF" />
      <stop offset="100%" stop-color="#A371F7" />
    </linearGradient>
    <filter id="heroGlow" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="0" dy="3" stdDeviation="6" flood-color="#000000" flood-opacity="0.6"/>
    </filter>
    <clipPath id="avatarClip">
      <circle cx="{avatar_cx:.1f}" cy="{avatar_cy:.1f}" r="{avatar_r}" />
    </clipPath>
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
    .dot-red {{ fill: #FF5F56; }}
    .dot-yellow {{ fill: #FFBD2E; }}
    .dot-green {{ fill: #27C93F; }}
    .hero-name {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Montserrat", "Arial Black", sans-serif;
      font-size: 30px;
      font-weight: 900;
      letter-spacing: 2px;
      fill: url(#heroTitleGrad);
    }}
    .hero-role {{
      font-family: "SF Mono", "Fira Code", Consolas, monospace;
      font-size: 13px;
      font-weight: 600;
      fill: #58A6FF;
      letter-spacing: 0.8px;
    }}
    .hero-location {{
      font-family: "SF Mono", "Fira Code", Consolas, monospace;
      font-size: 12px;
      font-weight: 500;
      fill: #8B949E;
    }}
    .ck, .ck-static {{
      font-family: "SF Mono", "Fira Code", Consolas, monospace;
      font-size: 12px;
      font-weight: 600;
      fill: #79C0FF;
    }}
    .ck {{ opacity: 0; }}
    @keyframes ck10 {{
      0% {{ opacity: 1; }}
      10% {{ opacity: 0; }}
      100% {{ opacity: 0; }}
    }}
    @keyframes ck6 {{
      0% {{ opacity: 1; }}
      16.6667% {{ opacity: 0; }}
      100% {{ opacity: 0; }}
    }}
    @keyframes ck24 {{
      0% {{ opacity: 1; }}
      4.1667% {{ opacity: 0; }}
      100% {{ opacity: 0; }}
    }}
    {clock_css}
  </style>

  <!-- Container -->
  <rect x="1" y="1" width="{card_width - 2}" height="{card_height - 2}" class="terminal-bg" filter="url(#heroGlow)" />

  <!-- Terminal Window Bar -->
  <path d="M 1 11 A 10 10 0 0 1 11 1 L {card_width - 11} 1 A 10 10 0 0 1 {card_width - 1} 11 L {card_width - 1} 36 L 1 36 Z" class="terminal-header" />

  <!-- Window Controls -->
  <circle cx="20" cy="18" r="5" class="dot-red" />
  <circle cx="36" cy="18" r="5" class="dot-yellow" />
  <circle cx="52" cy="18" r="5" class="dot-green" />

  <!-- Hero Name -->
  <text x="32" y="86" class="hero-name">{name}</text>

  <!-- Role Subtitle (no thunder icon) -->
  <text x="32" y="114" class="hero-role">{role}</text>

  <!-- Location + Day/Date + Live Ticking Clock (no location logo) -->
  <text x="32" y="140" class="hero-location">{html.escape(prefix_text)}</text>
  {clock_xml}
{avatar_xml}
</svg>
"""
    return svg


def main():
    config = load_config()
    print("Generating Hero banner SVG...")
    svg_content = build_hero_svg(config)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    with open(HERO_SVG_OUT, "w", encoding="utf-8") as f:
        f.write(svg_content)

    print(f"✓ Saved hero banner to {HERO_SVG_OUT}")


if __name__ == "__main__":
    main()
