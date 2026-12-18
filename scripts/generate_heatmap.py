#!/usr/bin/env python3
"""
generate_heatmap.py
Renders real GitHub contribution calendar activity into an animated dark-terminal
SVG heatmap with a spaceship shooter effect matching the repository's GitHub dark palette.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "config" / "profile.json"
CONTRIBS_PATH = ROOT_DIR / "data" / "contributions.json"
ASSETS_DIR = ROOT_DIR / "assets"
HEATMAP_OUT = ASSETS_DIR / "contribution-heatmap.svg"

# GitHub Dark Theme Green Spectrum (matches existing README theme)
LEVEL_COLORS = {
    0: "#161B22",
    1: "#0E4429",
    2: "#006D32",
    3: "#26A641",
    4: "#39D353"
}

SHIP_BG = "#161B22"
SHIP_STROKE = "url(#shipGrad)"
SHIP_COCKPIT = "#79C0FF"
THRUSTER_OUTER = "#FF6B00"
THRUSTER_CORE = "#FFD000"
LASER_COLOR = "#FF3B30"
LASER_CORE = "#FFE0E0"
SCORE_COLOR = "#39D353"
FLASH_BRIGHT = "#FF9500"
BOOM_YELLOW = "#FFD000"
BOOM_ORANGE = "#FF6B00"
CLEARED_COLOR = "#161B22"


def load_config():
    if not CONFIG_PATH.exists():
        return {"identity": {"username": "adisxix"}}
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_contributions():
    if not CONTRIBS_PATH.exists():
        return {
            "total_lifetime": 0,
            "total_past_year": 0,
            "active_days_past_year": 0,
            "current_streak": 0,
            "longest_streak": 0,
            "days": []
        }
    with open(CONTRIBS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def build_heatmap_svg(data, config):
    card_width = 890
    card_height = 268

    total_past_year = data.get("total_past_year", 0)
    total_lifetime = data.get("total_lifetime", 0)
    longest_streak = data.get("longest_streak", 0)

    days = data.get("days", [])
    if len(days) < 364:
        pad_count = 364 - len(days)
        padded_days = [{"date": "", "count": 0, "level": 0} for _ in range(pad_count)] + days
    else:
        padded_days = days[-364:]

    cell_size = 10.5
    cell_gap = 3.5
    step = cell_size + cell_gap
    grid_left = 65.0
    grid_top = 75.0

    # Spaceship flight path below the 7 heatmap rows
    ship_start_x = 50.0
    ship_end_x = 815.0
    ship_y = 205.0
    fly_end_pct = 85.0
    cycle_sec = 16.0

    cells_svg = []
    month_labels = []
    last_month_key = None
    last_col = -5

    # First pass: determine per-column target cell (highest count, tie-break toward bottom row)
    col_targets = {}
    col_totals = {}
    for i, day in enumerate(padded_days):
        col = i // 7
        row = i % 7
        count = day.get("count", 0)
        if count > 0:
            col_totals[col] = col_totals.get(col, 0) + count
            prev = col_targets.get(col)
            if prev is None or (count, row) > (prev["count"], prev["row"]):
                col_targets[col] = {"i": i, "col": col, "row": row, "count": count}

    target_indices = {t["i"]: col for col, t in col_targets.items()}
    target_meta = {}

    for i, day in enumerate(padded_days):
        col = i // 7
        row = i % 7

        level = day.get("level", 0)
        count = day.get("count", 0)
        if count > 0 and level == 0:
            level = 1
        color = LEVEL_COLORS.get(level, LEVEL_COLORS[0])

        x = grid_left + (col * step)
        y = grid_top + (row * step)

        if i in target_indices:
            idx = sorted(col_targets.keys()).index(col)
            target_meta[col] = {
                "x": x,
                "y": y,
                "cx": x + cell_size / 2.0,
                "cy": y + cell_size / 2.0,
                "color": color,
                "count": count,
                "level": level,
            }
            cells_svg.append(
                f'<rect class="sh-c n{idx}" x="{x:.1f}" y="{y:.1f}" width="{cell_size}" height="{cell_size}" rx="2.5" fill="{color}" />'
            )
        else:
            cells_svg.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell_size}" height="{cell_size}" rx="2.5" fill="{color}" />'
            )

        date_str = day.get("date", "")
        if date_str:
            try:
                dt = datetime.strptime(date_str, "%Y-%m-%d")
                m_key = f"{dt.year}-{dt.month:02d}"
                if m_key != last_month_key and (col - last_col >= 3):
                    month_name = dt.strftime("%b")
                    month_labels.append((month_name, x))
                    last_month_key = m_key
                    last_col = col
            except Exception:
                pass

    # Build spaceship shot/hit/flash/score keyframes
    active_cols = sorted(target_meta.keys())
    anim_css = []
    shots_svg = []
    flashes_svg = []
    scores_svg = []

    running_score = 0
    hit_times = []

    for idx, col in enumerate(active_cols):
        tgt = target_meta[col]
        cx = tgt["cx"]
        cy = tgt["cy"]
        base_color = tgt["color"]
        fire_pct = ((cx - ship_start_x) / (ship_end_x - ship_start_x)) * fly_end_pct
        fire_pct = max(0.5, min(fly_end_pct - 4.0, fire_pct))
        travel_pct = 2.0  # ~0.32s upward laser travel
        hit_pct = round(fire_pct + travel_pct, 2)
        fire_pct = round(fire_pct, 2)
        shot_end_pct = round(hit_pct + 0.35, 2)
        dim_pct = round(hit_pct + 1.5, 2)
        flash_end_pct = round(hit_pct + 3.2, 2)

        shot_start_y = ship_y - 18.0
        anim_css.append(
            f"@keyframes sh-s{idx} {{ "
            f"0%, {max(0.0, fire_pct - 0.01):.2f}% {{ opacity: 0; transform: translate({cx:.1f}px, {shot_start_y:.1f}px); }} "
            f"{fire_pct:.2f}% {{ opacity: 1; transform: translate({cx:.1f}px, {shot_start_y:.1f}px); }} "
            f"{hit_pct:.2f}% {{ opacity: 1; transform: translate({cx:.1f}px, {cy:.1f}px); }} "
            f"{shot_end_pct:.2f}%, 100% {{ opacity: 0; transform: translate({cx:.1f}px, {cy:.1f}px); }} "
            f"}} "
            f".sh-s.n{idx} {{ animation: sh-s{idx} {cycle_sec}s linear infinite; }}"
        )
        # Animate the target cell's own fill directly (zero anti-aliasing fringe!)
        anim_css.append(
            f"@keyframes sh-c{idx} {{ "
            f"0%, {max(0.0, hit_pct - 0.01):.2f}% {{ fill: {base_color}; }} "
            f"{hit_pct:.2f}% {{ fill: {FLASH_BRIGHT}; }} "
            f"{dim_pct:.2f}% {{ fill: {CLEARED_COLOR}; }} "
            f"92.00% {{ fill: {CLEARED_COLOR}; }} "
            f"96.00%, 100% {{ fill: {base_color}; }} "
            f"}} "
            f".sh-c.n{idx} {{ animation: sh-c{idx} {cycle_sec}s linear infinite; }}"
        )
        anim_css.append(
            f"@keyframes sh-f{idx} {{ "
            f"0%, {max(0.0, hit_pct - 0.01):.2f}% {{ opacity: 0; transform: translate({cx:.1f}px, {cy:.1f}px) scale(0.4); }} "
            f"{hit_pct:.2f}% {{ opacity: 1; transform: translate({cx:.1f}px, {cy:.1f}px) scale(0.6); }} "
            f"{flash_end_pct:.2f}%, 100% {{ opacity: 0; transform: translate({cx:.1f}px, {cy:.1f}px) scale(1.4); }} "
            f"}} "
            f".sh-f.n{idx} {{ animation: sh-f{idx} {cycle_sec}s ease-out infinite; }}"
        )

        shots_svg.append(
            f'<g class="sh-s n{idx}">'
            f'<rect x="-1.6" y="-7" width="3.2" height="14" rx="1.6" fill="{LASER_COLOR}" />'
            f'<rect x="-0.8" y="-7" width="1.6" height="6" rx="0.8" fill="{LASER_CORE}" />'
            f'</g>'
        )
        flashes_svg.append(
            f'<g class="sh-f n{idx}">'
            f'<circle cx="0" cy="0" r="6" fill="{BOOM_YELLOW}" opacity="0.65" />'
            f'<circle cx="0" cy="0" r="8" fill="none" stroke="{BOOM_ORANGE}" stroke-width="1.5" />'
            f'<path d="M-12 0H-5M5 0H12M0 -12V-5M0 5V12" stroke="{BOOM_YELLOW}" stroke-width="1.2" stroke-linecap="round" />'
            f'<path d="M-8.5 -8.5L-4 -4M4 4L8.5 8.5M8.5 -8.5L4 -4M-4 4L-8.5 8.5" stroke="{BOOM_ORANGE}" stroke-width="1.1" stroke-linecap="round" />'
            f'</g>'
        )

        running_score += col_totals[col]
        hit_times.append((hit_pct, running_score))

    for idx, (h_pct, sc_val) in enumerate(hit_times):
        next_pct = hit_times[idx + 1][0] if idx + 1 < len(hit_times) else 95.0
        if idx == 0:
            anim_css.append(
                f"@keyframes sh-kinit {{ "
                f"0% {{ opacity: 1; }} {max(0.0, h_pct - 0.01):.2f}% {{ opacity: 1; }} "
                f"{h_pct:.2f}%, 94.99% {{ opacity: 0; }} 95.00%, 100% {{ opacity: 1; }} "
                f"}} "
                f".sh-k.kinit {{ animation: sh-kinit {cycle_sec}s linear infinite; }}"
            )
            scores_svg.append(
                f'<text class="sh-k kinit" x="{grid_left:.1f}" y="{card_height - 16}">SCORE <tspan fill="{SCORE_COLOR}" font-weight="700">0</tspan></text>'
            )
        anim_css.append(
            f"@keyframes sh-k{idx} {{ "
            f"0%, {max(0.0, h_pct - 0.01):.2f}% {{ opacity: 0; }} "
            f"{h_pct:.2f}%, {max(h_pct, next_pct - 0.01):.2f}% {{ opacity: 1; }} "
            f"{next_pct:.2f}%, 100% {{ opacity: 0; }} "
            f"}} "
            f".sh-k.k{idx} {{ animation: sh-k{idx} {cycle_sec}s linear infinite; }}"
        )
        scores_svg.append(
            f'<text class="sh-k k{idx}" x="{grid_left:.1f}" y="{card_height - 16}">SCORE <tspan fill="{SCORE_COLOR}" font-weight="700">{sc_val:,}</tspan></text>'
        )

    cells_combined = "\n    ".join(cells_svg)
    shots_combined = "\n    ".join(shots_svg)
    flashes_combined = "\n    ".join(flashes_svg)
    scores_combined = "\n    ".join(scores_svg)
    anim_css_combined = "\n    ".join(anim_css)

    month_svg = [
        f'<text x="{x_pos:.1f}" y="{grid_top - 10}" class="grid-label">{month_name}</text>'
        for month_name, x_pos in month_labels
    ]
    months_combined = "\n    ".join(month_svg)

    weekdays_svg = f"""
    <text x="{grid_left - 12}" y="{grid_top + 1 * step + 8.5}" class="grid-label" text-anchor="end">Mon</text>
    <text x="{grid_left - 12}" y="{grid_top + 3 * step + 8.5}" class="grid-label" text-anchor="end">Wed</text>
    <text x="{grid_left - 12}" y="{grid_top + 5 * step + 8.5}" class="grid-label" text-anchor="end">Fri</text>
    """

    legend_right = card_width - 32
    legend_top = card_height - 26

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {card_width} {card_height}" width="{card_width}" height="{card_height}">
  <defs>
    <linearGradient id="shipGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#58A6FF" />
      <stop offset="50%" stop-color="#79C0FF" />
      <stop offset="100%" stop-color="#A371F7" />
    </linearGradient>
    <filter id="subtleGlowHeatmap" x="-5%" y="-5%" width="110%" height="110%">
      <feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="#000000" flood-opacity="0.5"/>
    </filter>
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
    .title-text {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 11.5px;
      font-weight: 700;
      letter-spacing: 0.6px;
      fill: #F0F6FC;
    }}
    .stats-summary {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 11px;
      font-weight: 500;
      fill: #8B949E;
    }}
    .stats-strong {{
      font-weight: 700;
      fill: #39D353;
    }}
    .grid-label {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 9.5px;
      font-weight: 500;
      fill: #8B949E;
    }}
    .legend-text {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 10px;
      fill: #8B949E;
    }}
    .sh-k {{
      font-family: "SF Mono", "Fira Code", Consolas, monospace;
      font-size: 10px;
      font-weight: 600;
      fill: #8B949E;
      opacity: 0;
    }}
    .sh-s, .sh-f {{ opacity: 0; }}
    .sh-ship {{
      animation: sh-fly {cycle_sec}s linear infinite;
    }}
    @keyframes sh-fly {{
      0% {{ opacity: 1; transform: translate({ship_start_x:.1f}px, {ship_y:.1f}px); }}
      {fly_end_pct:.2f}% {{ opacity: 1; transform: translate({ship_end_x:.1f}px, {ship_y:.1f}px); }}
      88.00% {{ opacity: 0; transform: translate({ship_end_x + 12:.1f}px, {ship_y:.1f}px); }}
      93.00% {{ opacity: 0; transform: translate({ship_start_x:.1f}px, {ship_y:.1f}px); }}
      96.00%, 100% {{ opacity: 1; transform: translate({ship_start_x:.1f}px, {ship_y:.1f}px); }}
    }}
    .sh-flame {{
      animation: sh-flicker 0.2s alternate infinite;
    }}
    @keyframes sh-flicker {{
      from {{ opacity: 0.5; }}
      to {{ opacity: 1; }}
    }}
    {anim_css_combined}
  </style>

  <!-- Container -->
  <rect x="1" y="1" width="{card_width - 2}" height="{card_height - 2}" class="terminal-bg" filter="url(#subtleGlowHeatmap)" />

  <!-- Terminal Window Bar -->
  <path d="M 1 11 A 10 10 0 0 1 11 1 L {card_width - 11} 1 A 10 10 0 0 1 {card_width - 1} 11 L {card_width - 1} 36 L 1 36 Z" class="terminal-header" />

  <!-- Window Controls -->
  <circle cx="20" cy="18" r="5" class="dot-red" />
  <circle cx="36" cy="18" r="5" class="dot-yellow" />
  <circle cx="52" cy="18" r="5" class="dot-green" />

  <!-- Title & Headline Stats -->
  <text x="76" y="22" class="title-text">CONTRIBUTIONS</text>
  <text x="{card_width - 25}" y="22" class="stats-summary" text-anchor="end">
    <tspan class="stats-strong">{total_past_year:,}</tspan> in last 12 months · <tspan class="stats-strong">{total_lifetime:,}</tspan> lifetime · <tspan class="stats-strong">{longest_streak}d</tspan> max streak
  </text>

  <!-- Labels -->
  {months_combined}
  {weekdays_svg}

  <!-- Contribution Squares Grid -->
  <g>
    {cells_combined}
  </g>

  <!-- Laser Shots -->
  <g>
    {shots_combined}
  </g>

  <!-- Impact Flashes -->
  <g>
    {flashes_combined}
  </g>

  <!-- Subtle Flight Line (behind ship) -->
  <line x1="42" y1="{ship_y:.1f}" x2="{card_width - 32}" y2="{ship_y:.1f}" stroke="#21262D" stroke-width="1" stroke-dasharray="4 4" />

  <!-- Spaceship -->
  <g class="sh-ship">
    <g transform="scale(1.15)">
      <polygon points="0,-13 6,-3 14,6 6,6 4,10 -4,10 -6,6 -14,6 -6,-3" fill="{SHIP_BG}" stroke="{SHIP_STROKE}" stroke-width="1.4" stroke-linejoin="round" />
      <circle cx="0" cy="-1" r="2.2" fill="{SHIP_COCKPIT}" />
      <polygon class="sh-flame" points="-3.4,10 0,17 3.4,10" fill="{THRUSTER_OUTER}" />
      <polygon class="sh-flame" points="-1.7,10 0,14 1.7,10" fill="{THRUSTER_CORE}" />
    </g>
  </g>

  <!-- Live Score Counter -->
  <g>
    {scores_combined}
  </g>

  <!-- Legend -->
  <g transform="translate({legend_right - 130}, {legend_top})">
    <text x="0" y="9" class="legend-text" text-anchor="end">Less</text>
    <rect x="8" y="0" width="10" height="10" rx="2" fill="{LEVEL_COLORS[0]}" />
    <rect x="22" y="0" width="10" height="10" rx="2" fill="{LEVEL_COLORS[1]}" />
    <rect x="36" y="0" width="10" height="10" rx="2" fill="{LEVEL_COLORS[2]}" />
    <rect x="50" y="0" width="10" height="10" rx="2" fill="{LEVEL_COLORS[3]}" />
    <rect x="64" y="0" width="10" height="10" rx="2" fill="{LEVEL_COLORS[4]}" />
    <text x="82" y="9" class="legend-text">More</text>
  </g>
</svg>
"""
    return svg


def main():
    config = load_config()
    data = load_contributions()
    print("Generating contribution heatmap SVG...")
    svg_content = build_heatmap_svg(data, config)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    with open(HEATMAP_OUT, "w", encoding="utf-8") as f:
        f.write(svg_content)

    print(f"✓ Saved contribution heatmap to {HEATMAP_OUT}")


if __name__ == "__main__":
    main()
