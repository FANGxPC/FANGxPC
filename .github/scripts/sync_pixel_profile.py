#!/usr/bin/env python3
"""Generate 8-bit pixel-art SVGs for greeting, pinned repos, and contribution heatmap."""

import html as html_lib
import json
import os
import random
import re
import textwrap
import time
import urllib.request
from typing import Callable
from xml.sax.saxutils import escape

USERNAME = os.environ.get("GITHUB_USERNAME", "FANGxPC")
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSETS_DIR = os.path.join(REPO_ROOT, "assets")
README_PATH = os.path.join(REPO_ROOT, "README.md")

DEFAULT_PIN_FALLBACK = [
    {
        "name": "autonomous-rnd-system",
        "description": "An autonomous multi-agent system that transforms a single high-level idea into a fully structured R&D workflow—handling research, planning, scheduling, and workspace setup.",
        "url": f"https://github.com/{USERNAME}/autonomous-rnd-system",
        "stars": 0,
        "forks": 1,
        "language": "Python",
    },
    {
        "name": "RakshaOS",
        "description": "RakshaOS intercepts suspicious digital inputs (messages, screenshots, QR codes) and passes them through an AI reasoning pipeline to determine risk.",
        "url": f"https://github.com/{USERNAME}/RakshaOS",
        "stars": 0,
        "forks": 0,
        "language": "HTML",
    },
    {
        "name": "BioLoop-AI_Vision_Waste_To_Energy_Decision_System",
        "description": "Yantra hackathon Project",
        "url": f"https://github.com/{USERNAME}/BioLoop-AI_Vision_Waste_To_Energy_Decision_System",
        "stars": 0,
        "forks": 0,
        "language": "Python",
    },
    {
        "name": "paripari",
        "description": "An AI-powered, repository-aware coding copilot that leverages Paritok Compression to understand entire codebases, navigate large repositories intelligently, and generate precise bug fixes at a fraction of the cost.",
        "url": f"https://github.com/{USERNAME}/paripari",
        "stars": 0,
        "forks": 0,
        "language": "TypeScript",
    },
    {
        "name": "edge-hand-sign",
        "description": "Real-time conversational sign language translation pipeline running fully on-device for absolute privacy.",
        "url": f"https://github.com/{USERNAME}/edge-hand-sign",
        "stars": 0,
        "forks": 0,
        "language": "Python",
    },
    {
        "name": "munzir-early-warning-system",
        "description": "An exposure-aware, privacy-preserving early warning system fusing environmental telemetry and syndromic data for automated public health and workforce safety decisions.",
        "url": f"https://github.com/{USERNAME}/munzir-early-warning-system",
        "stars": 0,
        "forks": 0,
        "language": "Python",
    },
]

LANG_COLORS = {
    "Python": "#3ee0cc",
    "TypeScript": "#7c8cff",
    "JavaScript": "#f5c256",
    "HTML": "#f05662",
    "CSS": "#b48ef7",
    "C++": "#f0688d",
    "C": "#85b2c2",
    "Java": "#eb8b62",
}

PIN_ACCENTS = ["#3ee0cc", "#f05662", "#7c8cff", "#f5c256", "#4cd496", "#64b5f6"]

FONT_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    ",": ["00000", "00000", "00000", "00000", "00100", "00100", "01000"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
}


def http_json(url: str, data: bytes | None = None, headers: dict | None = None) -> dict:
    req = urllib.request.Request(url, data=data, headers=headers or {"User-Agent": "FANGxPC-PixelSync"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _attach_all_time_contri(extra: dict) -> None:
    """Populate all-time contribution totals and daily list onto extra when available."""
    try:
        all_hist = http_json(f"https://github-contributions-api.jogruber.de/v4/{USERNAME}")
        extra["all_time_contri"] = sum(all_hist.get("total", {}).values())
        extra["all_time_days"] = sorted(all_hist.get("contributions", []), key=lambda x: x["date"])
    except Exception:
        pass


def fetch_github_data() -> tuple[list[dict], dict, dict]:
    """Fetch pinned repositories, 12-month calendar, and all-time stats via GraphQL or REST fallback."""
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
              totalCount
              nodes {
                forkCount
                primaryLanguage { name }
              }
            }
            pinnedItems(first: 6, types: REPOSITORY) {
              nodes {
                ... on Repository {
                  name
                  description
                  url
                  stargazerCount
                  forkCount
                  primaryLanguage { name }
                }
              }
            }
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    date
                    contributionCount
                    contributionLevel
                  }
                }
              }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
        res = http_json(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "FANGxPC-PixelSync",
            },
        )
        user = res["data"]["user"]
        pins = [
            {
                "name": node["name"],
                "description": node.get("description") or "No description provided.",
                "url": node["url"],
                "stars": node.get("stargazerCount", 0),
                "forks": node.get("forkCount", 0),
                "language": (node.get("primaryLanguage") or {}).get("name") or "Code",
            }
            for node in user["pinnedItems"]["nodes"]
        ]
        cal = user["contributionsCollection"]["contributionCalendar"]
        repo_nodes = user["repositories"]["nodes"]
        lang_counts: dict[str, int] = {}
        for r in repo_nodes:
            lang_name = (r.get("primaryLanguage") or {}).get("name")
            if lang_name:
                lang_counts[lang_name] = lang_counts.get(lang_name, 0) + 1
        extra: dict = {
            "repos": user["repositories"]["totalCount"],
            "followers": user["followers"]["totalCount"],
            "forks": sum(r.get("forkCount", 0) for r in repo_nodes),
            "top_langs": sorted(lang_counts.items(), key=lambda x: -x[1])[:4],
        }
        _attach_all_time_contri(extra)
        return pins, cal, extra

    # Public REST fallback (for local runs without GITHUB_TOKEN)
    pins = []
    pins_ok = True
    for item in DEFAULT_PIN_FALLBACK:
        try:
            d = http_json(f"https://api.github.com/repos/{USERNAME}/{item['name']}")
            pins.append(
                {
                    "name": d["name"],
                    "description": d.get("description") or "No description provided.",
                    "url": d["html_url"],
                    "stars": d.get("stargazers_count", 0),
                    "forks": d.get("forks_count", 0),
                    "language": d.get("language") or "Code",
                }
            )
        except Exception:
            pins_ok = False
            break
    if not pins_ok:
        pins = list(DEFAULT_PIN_FALLBACK)

    lang_counts: dict[str, int] = {}
    repos_cnt, followers_cnt, forks_sum = 23, 3, 5
    try:
        u_info = http_json(f"https://api.github.com/users/{USERNAME}")
        repos_cnt = u_info.get("public_repos", 23)
        followers_cnt = u_info.get("followers", 3)
        all_repos = http_json(f"https://api.github.com/users/{USERNAME}/repos?sort=pushed&per_page=100")
        forks_sum = 0
        for r in all_repos:
            if not r.get("fork"):
                forks_sum += r.get("forks_count", 0)
                lang_name = r.get("language")
                if lang_name:
                    lang_counts[lang_name] = lang_counts.get(lang_name, 0) + 1
    except Exception:
        lang_counts = {"Python": 11, "TypeScript": 3, "C": 2, "Jupyter Notebook": 2}

    extra: dict = {
        "repos": repos_cnt,
        "followers": followers_cnt,
        "forks": forks_sum,
        "top_langs": sorted(lang_counts.items(), key=lambda x: -x[1])[:4],
    }
    _attach_all_time_contri(extra)

    try:
        raw_cal = http_json(f"https://github-contributions-api.jogruber.de/v4/{USERNAME}?y=last")
        days = raw_cal.get("contributions", [])
        total = raw_cal.get("total", {}).get("lastYear", sum(d.get("count", 0) for d in days))
    except Exception:
        days = extra.get("all_time_days", [])[-371:]
        total = sum(d.get("count", 0) for d in days)
    level_map = {
        0: "NONE",
        1: "FIRST_QUARTILE",
        2: "SECOND_QUARTILE",
        3: "THIRD_QUARTILE",
        4: "FOURTH_QUARTILE",
    }
    weeks = []
    for i in range(0, len(days), 7):
        chunk = days[i : i + 7]
        weeks.append(
            {
                "contributionDays": [
                    {
                        "date": d["date"],
                        "contributionCount": d["count"],
                        "contributionLevel": level_map.get(d["level"], "NONE"),
                    }
                    for d in chunk
                ]
            }
        )
    cal = {"totalContributions": total, "weeks": weeks}
    return pins, cal, extra


MONO_FONT = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"


def render_pixel_text(
    text: str,
    start_x: float,
    y: float,
    px: float,
    color: str | Callable[[int], str],
    char_gap: float = 1,
) -> tuple[list[str], float]:
    """Render pixel text using FONT_5X7 into SVG rects and return (rects, next_x)."""
    rects: list[str] = []
    cx = float(start_x)
    for idx, ch in enumerate(text):
        glyph = FONT_5X7.get(ch)
        if ch == " " or not glyph:
            cx += 3 * px
            continue
        fill = color(idx) if callable(color) else color
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    rects.append(
                        f'<rect x="{cx + c * px:g}" y="{y + r * px:g}" width="{px:g}" height="{px:g}" fill="{fill}"/>'
                    )
        cx += 5 * px + char_gap
    return rects, cx


def generate_pixel_greeting() -> str:
    px = 4
    y_top = 10
    rects, x_cursor = render_pixel_text(
        "HEY! I'M MD SADIQUE IMAM",
        start_x=14,
        y=y_top,
        px=px,
        color=lambda i: "#3ee0cc" if i < 4 else ("#f05662" if i < 8 else "#e6f5f4"),
        char_gap=px,
    )

    cursor_x = int(x_cursor + 2)
    width = cursor_x + 28
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 48" width="100%">
  <style>
    .cur {{ animation: breathe 2.4s ease-in-out infinite; }}
    @keyframes breathe {{ 0%, 100% {{ opacity: 0.95; }} 50% {{ opacity: 0.3; }} }}
  </style>
  {"".join(rects)}
  <rect x="{cursor_x}" y="{y_top}" width="10" height="{7 * px}" fill="#f5c256" class="cur"/>
</svg>
'''


def generate_pin_svg(repo: dict, idx: int = 0) -> str:
    name = repo["name"]
    lang = repo["language"]
    lang_clr = LANG_COLORS.get(lang, "#3ee0cc")
    accent = PIN_ACCENTS[idx % len(PIN_ACCENTS)]
    desc = " ".join((repo.get("description") or "").split())

    disp_name = name if len(name) <= 50 else name[:47] + "..."
    desc_lines = textwrap.wrap(desc, width=60)
    if len(desc_lines) > 3:
        desc_lines = desc_lines[:3]
        desc_lines[-1] = desc_lines[-1][:57].rstrip() + "..."

    dy = 56
    desc_svg = []
    for dl in desc_lines:
        desc_svg.append(f'<text x="44" y="{dy}" class="desc">{escape(dl)}</text>')
        dy += 18

    meta_y = dy + 4
    h = meta_y + 22
    w = 560
    lang_x = 44
    lang_text_x = lang_x + 15
    stars_x = lang_text_x + max(len(lang), 4) * 8 + 26
    forks_x = stars_x + len(str(repo["stars"])) * 8 + 38

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%">
  <style>
    .repo-name {{ font-family: {MONO_FONT}; font-size: 14.5px; font-weight: 700; }}
    .desc {{ font-family: {MONO_FONT}; font-size: 12.5px; font-weight: 600; fill: #b8d1d0; }}
    .meta {{ font-family: {MONO_FONT}; font-size: 12px; font-weight: 700; fill: #7ca7aa; }}
  </style>

  <!-- Stepped Pixel Horizontal Tile -->
  <rect x="6" y="0" width="{w - 12}" height="{h}" fill="#30363d"/>
  <rect x="0" y="6" width="{w}" height="{h - 12}" fill="#30363d"/>
  <rect x="4" y="4" width="{w - 8}" height="{h - 8}" fill="#0d1117"/>
  <rect x="4" y="4" width="6" height="{h - 8}" fill="{accent}"/>

  <!-- Pixel Cartridge / Repo Icon -->
  <g transform="translate(18, 15)" shape-rendering="crispEdges">
    <rect x="0" y="0" width="18" height="18" fill="#161b22"/>
    <rect x="2" y="2" width="14" height="10" fill="{accent}"/>
    <rect x="6" y="5" width="6" height="5" fill="#0d1117"/>
    <rect x="3" y="14" width="12" height="2" fill="#8b949e"/>
  </g>

  <!-- Repo Title & Open Arrow -->
  <text x="44" y="29" class="repo-name" fill="{accent}">{escape(disp_name)}</text>
  <g transform="translate({w - 26}, 19)" shape-rendering="crispEdges">
    <rect x="0" y="0" width="3" height="10" fill="{accent}"/>
    <rect x="3" y="2" width="3" height="6" fill="{accent}"/>
    <rect x="6" y="4" width="3" height="2" fill="{accent}"/>
  </g>

  <!-- Subtle Horizontal Rule & Full Brief Description -->
  <rect x="44" y="38" width="{w - 60}" height="1" fill="#21262d"/>
  {"".join(desc_svg)}

  <!-- Bottom Pixel Telemetry Row -->
  <rect x="{lang_x}" y="{meta_y}" width="9" height="9" fill="{lang_clr}"/>
  <text x="{lang_text_x}" y="{meta_y + 9}" class="meta" style="fill: #e6f5f4;">{escape(lang)}</text>

  <rect x="{stars_x}" y="{meta_y}" width="9" height="9" fill="#f5c256"/>
  <rect x="{stars_x + 2}" y="{meta_y + 2}" width="5" height="5" fill="#fff0b8"/>
  <text x="{stars_x + 15}" y="{meta_y + 9}" class="meta">{repo["stars"]}</text>

  <rect x="{forks_x}" y="{meta_y}" width="3" height="9" fill="#7c8cff"/>
  <rect x="{forks_x + 6}" y="{meta_y}" width="3" height="6" fill="#7c8cff"/>
  <rect x="{forks_x + 3}" y="{meta_y + 3}" width="3" height="2" fill="#7c8cff"/>
  <text x="{forks_x + 14}" y="{meta_y + 9}" class="meta">{repo["forks"]}</text>
</svg>
'''


def generate_heatmap_svg(cal: dict) -> str:
    weeks = cal.get("weeks", [])[-53:]
    total = cal.get("totalContributions", 0)
    palette = {
        "NONE": "#161b22",
        "FIRST_QUARTILE": "#0e4429",
        "SECOND_QUARTILE": "#006d32",
        "THIRD_QUARTILE": "#26a641",
        "FOURTH_QUARTILE": "#39d353",
    }
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    cell = 10
    gap = 2
    start_x = 46
    start_y = 60

    cells_svg = []
    month_labels = []
    last_month = None
    for wi, week in enumerate(weeks):
        x = start_x + wi * (cell + gap)
        days = week.get("contributionDays", [])
        if days:
            m = int(days[0]["date"].split("-")[1]) - 1
            if m != last_month and wi < len(weeks) - 1:
                month_labels.append(f'<text x="{x}" y="52" class="lbl">{months[m]}</text>')
                last_month = m
        for di, day in enumerate(days):
            y = start_y + di * (cell + gap)
            lvl = day.get("contributionLevel", "NONE")
            color = palette.get(lvl, "#161b22")
            cells_svg.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{color}"/>')

    width = 700
    height = 180
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%">
  <style>
    .hdr {{ font-family: {MONO_FONT}; font-size: 13px; font-weight: 700; letter-spacing: 0.5px; }}
    .lbl {{ font-family: {MONO_FONT}; font-size: 11px; font-weight: 700; fill: #7ca7aa; }}
  </style>

  <!-- Stepped Pixel Frame -->
  <rect x="8" y="0" width="{width - 16}" height="{height}" fill="#30363d"/>
  <rect x="0" y="8" width="{width}" height="{height - 16}" fill="#30363d"/>
  <rect x="8" y="4" width="{width - 16}" height="{height - 8}" fill="#161b22"/>
  <rect x="4" y="8" width="{width - 8}" height="{height - 16}" fill="#161b22"/>
  <rect x="12" y="12" width="{width - 24}" height="{height - 24}" fill="#0d1117"/>

  <!-- Title Strip -->
  <rect x="12" y="12" width="{width - 24}" height="24" fill="#161b22"/>
  <rect x="12" y="36" width="{width - 24}" height="2" fill="#30363d"/>
  <rect x="24" y="19" width="10" height="10" fill="#39d353"/>
  <text x="42" y="29" class="hdr" fill="#3ee0cc">CONTRIBUTION_MATRIX.DAT</text>
  <text x="{width - 24}" y="29" text-anchor="end" class="hdr" fill="#f5c256">{total} CONTRIBUTIONS (LAST 12M)</text>

  <!-- Day Labels -->
  <text x="18" y="80" class="lbl">MON</text>
  <text x="18" y="104" class="lbl">WED</text>
  <text x="18" y="128" class="lbl">FRI</text>

  {"".join(month_labels)}
  <g shape-rendering="crispEdges">{"".join(cells_svg)}</g>

  <!-- Legend -->
  <text x="{width - 168}" y="160" class="lbl">LESS</text>
  <rect x="{width - 134}" y="151" width="10" height="10" fill="#161b22"/>
  <rect x="{width - 120}" y="151" width="10" height="10" fill="#0e4429"/>
  <rect x="{width - 106}" y="151" width="10" height="10" fill="#006d32"/>
  <rect x="{width - 92}" y="151" width="10" height="10" fill="#26a641"/>
  <rect x="{width - 78}" y="151" width="10" height="10" fill="#39d353"/>
  <text x="{width - 62}" y="160" class="lbl">MORE</text>
</svg>
'''


FALLBACK_QUOTES = [
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"),
    ("Programs must be written for people to read, and only incidentally for machines to execute.", "Harold Abelson"),
    ("Talk is cheap. Show me the code.", "Linus Torvalds"),
    ("First, solve the problem. Then, write the code.", "John Johnson"),
    ("The best way to predict the future is to invent it.", "Alan Kay"),
]


def fetch_quote() -> tuple[str, str]:
    try:
        req = urllib.request.Request(
            "https://quotes-github-readme.vercel.app/api?type=horizontal",
            headers={"User-Agent": "FANGxPC-PixelSync"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            svg = resp.read().decode("utf-8", "ignore")
        q_m = re.search(r"<h3>(.*?)</h3>", svg, re.DOTALL)
        a_m = re.search(r"<p>(.*?)</p>", svg, re.DOTALL)
        if q_m and a_m:
            q = " ".join(html_lib.unescape(re.sub(r"<[^>]+>", "", q_m.group(1))).split())
            a = " ".join(html_lib.unescape(re.sub(r"<[^>]+>", "", a_m.group(1))).split()).lstrip("- ").strip()
            if q and a and len(q) <= 210:
                return q, a
    except Exception:
        pass
    return random.choice(FALLBACK_QUOTES)


def generate_pixel_quote_svg(quote: str, author: str) -> str:
    lines = textwrap.wrap(quote, width=55)[:3]
    if len(textwrap.wrap(quote, width=55)) > 3:
        lines[-1] = lines[-1][:51].rstrip() + "..."

    line_svgs = []
    y = 54
    for ln in lines:
        line_svgs.append(f'<text x="126" y="{y}" class="q-text">{escape(ln)}</text>')
        y += 18

    width = 620
    height = 122
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%">
  <style>
    .hdr {{ font-family: {MONO_FONT}; font-size: 11.5px; font-weight: 700; letter-spacing: 0.8px; fill: #afa2d4; }}
    .q-text {{ font-family: {MONO_FONT}; font-size: 13px; font-weight: 700; fill: #d8dee9; }}
    .author {{ font-family: {MONO_FONT}; font-size: 12px; font-weight: 700; fill: #84b6cf; }}
  </style>

  <!-- Stepped Pixel RPG Dialogue Frame -->
  <rect x="8" y="0" width="{width - 16}" height="{height}" fill="#2b3642"/>
  <rect x="0" y="8" width="{width}" height="{height - 16}" fill="#2b3642"/>
  <rect x="8" y="4" width="{width - 16}" height="{height - 8}" fill="#182029"/>
  <rect x="4" y="8" width="{width - 8}" height="{height - 16}" fill="#182029"/>
  <rect x="12" y="12" width="{width - 24}" height="{height - 24}" fill="#121820"/>

  <!-- Corner Pixel Rivets -->
  <rect x="16" y="16" width="6" height="6" fill="#d4a07d"/>
  <rect x="{width - 22}" y="16" width="6" height="6" fill="#afa2d4"/>
  <rect x="16" y="{height - 22}" width="6" height="6" fill="#84b6cf"/>
  <rect x="{width - 22}" y="{height - 22}" width="6" height="6" fill="#8cc4a2"/>

  <!-- Left Pixel Open Tome / Journal Portrait -->
  <rect x="26" y="24" width="74" height="74" fill="#2b3642"/>
  <rect x="28" y="26" width="70" height="70" fill="#182029"/>
  <g transform="translate(37, 37)" shape-rendering="crispEdges">
    <!-- Book Cover -->
    <rect x="2" y="10" width="48" height="32" fill="#5c688a"/>
    <rect x="4" y="6" width="21" height="32" fill="#dde5ed"/>
    <rect x="27" y="6" width="21" height="32" fill="#c8d3de"/>
    <rect x="25" y="8" width="2" height="32" fill="#3b445e"/>
    <!-- Pixel Text Lines on Pages -->
    <rect x="7" y="12" width="14" height="3" fill="#84b6cf"/>
    <rect x="7" y="18" width="12" height="3" fill="#8c98a6"/>
    <rect x="7" y="24" width="14" height="3" fill="#afa2d4"/>
    <rect x="30" y="12" width="14" height="3" fill="#d4a07d"/>
    <rect x="30" y="18" width="12" height="3" fill="#8c98a6"/>
    <rect x="30" y="24" width="14" height="3" fill="#8cc4a2"/>
    <!-- Warm Oat Bookmark Tab -->
    <rect x="23" y="0" width="6" height="5" fill="#d4ba82"/>
  </g>

  <!-- Dialogue Header -->
  <text x="114" y="30" class="hdr">WISDOM_LOG.MD // DAILY BYTE</text>
  <rect x="114" y="35" width="{width - 140}" height="1" fill="#222c38"/>

  <!-- Pixel Open Quote Sprite -->
  <rect x="112" y="46" width="4" height="8" fill="#d4a07d"/>
  <rect x="118" y="46" width="4" height="8" fill="#d4a07d"/>

  {"".join(line_svgs)}

  <!-- Author & Marker -->
  <text x="{width - 52}" y="103" text-anchor="end" class="author">- {escape(author)}</text>
  <g transform="translate({width - 42}, 93)" shape-rendering="crispEdges">
    <rect x="0" y="0" width="10" height="3" fill="#8cc4a2"/>
    <rect x="2" y="3" width="6" height="3" fill="#8cc4a2"/>
    <rect x="4" y="6" width="2" height="2" fill="#8cc4a2"/>
  </g>
</svg>
'''


BUTTON_ICONS = {
    "views": [
        "0001111000",
        "0110000110",
        "1000110001",
        "1001111001",
        "1001111001",
        "1000110001",
        "0110000110",
        "0001111000",
    ],
    "leetcode": [
        "0000110000",
        "0001001000",
        "0010000000",
        "0100011100",
        "0100100000",
        "0010011100",
        "0001000000",
        "0000111100",
    ],
    "portfolio": [
        "0001111000",
        "0001001000",
        "1111111111",
        "1000000001",
        "1001111001",
        "1000000001",
        "1000000001",
        "1111111111",
    ],
    "linkedin": [
        "11000000",
        "00000000",
        "11011100",
        "11010010",
        "11010010",
        "11010010",
        "11010010",
        "11010010",
    ],
    "email": [
        "1111111111",
        "1100000011",
        "1010000101",
        "1001001001",
        "1000110001",
        "1000000001",
        "1000000001",
        "1111111111",
    ],
    "resume": [
        "11111100",
        "10000110",
        "10110010",
        "10000010",
        "10111010",
        "10000010",
        "10111010",
        "11111110",
    ],
}


def fetch_komarev_views() -> str:
    try:
        req = urllib.request.Request(
            f"https://komarev.com/ghpvc/?username={USERNAME}&style=for-the-badge",
            headers={"User-Agent": "FANGxPC-PixelSync"},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            svg = resp.read().decode("utf-8", "ignore")
        m = re.search(r'aria-label="[^"]*?:\s*(\d+)"', svg)
        if m:
            return m.group(1)
    except Exception:
        pass
    return "12"


HEADING_ICONS = {
    "tech": [
        "0001101100",
        "0011101110",
        "0001111100",
        "0000111000",
        "0001111100",
        "0011101110",
        "0111000111",
        "0110000011",
    ],
    "pins": [
        "0000011100",
        "0000111110",
        "0001111100",
        "0011111000",
        "0001110000",
        "0010100000",
        "0100000000",
        "1000000000",
    ],
    "heatmap": [
        "1111111111",
        "1000000001",
        "1011011011",
        "1011011011",
        "1000000001",
        "1011011011",
        "1011011011",
        "1111111111",
    ],
    "stats": [
        "0000001100",
        "0000001100",
        "0001101100",
        "0001101100",
        "1101101100",
        "1101101100",
        "1101101111",
        "1111111111",
    ],
}


def generate_pixel_heading_svg(title: str, accent: str, icon_key: str) -> str:
    icon_px = 2.5
    text_px = 3
    icon_rows = HEADING_ICONS[icon_key]
    icon_rects = []
    for r, row in enumerate(icon_rows):
        for c, bit in enumerate(row):
            if bit == "1":
                clr = "#79c0ff" if (icon_key == "pins" and r >= 5 and c <= 3) else accent
                icon_rects.append(
                    f'<rect x="{2 + c * icon_px:g}" y="{6 + r * icon_px:g}" width="{icon_px:g}" height="{icon_px:g}" fill="{clr}"/>'
                )

    text_rects, cx = render_pixel_text(title.upper(), start_x=34, y=6, px=text_px, color=accent, char_gap=2)

    width = 640
    bar_w = int(min(cx + 6, 420))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 36" width="100%">
  {"".join(icon_rects)}
  {"".join(text_rects)}
  <rect x="0" y="31" width="{width}" height="2" fill="#30363d"/>
  <rect x="0" y="31" width="{bar_w}" height="2" fill="{accent}"/>
</svg>
'''


def generate_pixel_button_svg(label: str, accent: str, icon_key: str, icon_fg: str = "#ffffff", right_text: str = "") -> str:
    px = 2
    icon_rows = BUTTON_ICONS[icon_key]
    icon_w = len(icon_rows[0]) * px
    icon_pad_x = 7
    icon_box_w = icon_pad_x * 2 + icon_w

    icon_rects = []
    iy = (28 - len(icon_rows) * px) // 2
    for r, row in enumerate(icon_rows):
        for c, bit in enumerate(row):
            if bit == "1":
                icon_rects.append(
                    f'<rect x="{icon_pad_x + c * px}" y="{iy + r * px}" width="{px}" height="{px}" fill="{icon_fg}"/>'
                )

    text_x = icon_box_w + 7
    text_y = (28 - 7 * px) // 2
    text_rects, cx = render_pixel_text(label.upper(), start_x=text_x, y=text_y, px=px, color="#dceceb")

    extra_bg = ""
    shadow_w = 0
    if right_text:
        cx += 4
        rbox_x = int(cx)
        right_rects, rx = render_pixel_text(right_text.upper(), start_x=rbox_x + 6, y=text_y, px=px, color="#f0f7f6")
        text_rects.extend(right_rects)
        total_w = int(rx + 6)
        shadow_w = rbox_x - icon_box_w
        extra_bg = f'<rect x="{rbox_x}" y="2" width="{total_w - rbox_x - 2}" height="24" fill="{accent}"/>'
    else:
        total_w = int(cx + 6)
        shadow_w = total_w - icon_box_w - 2

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} 28" width="{total_w}" height="28">
  <!-- Stepped 8-bit Pixel Button Frame -->
  <rect x="2" y="0" width="{total_w - 4}" height="28" fill="{accent}"/>
  <rect x="0" y="2" width="{total_w}" height="24" fill="{accent}"/>
  <rect x="2" y="2" width="{icon_box_w - 2}" height="24" fill="{accent}"/>
  <rect x="{icon_box_w}" y="2" width="{total_w - icon_box_w - 2}" height="24" fill="#12232b"/>
  <rect x="{icon_box_w}" y="24" width="{shadow_w}" height="2" fill="#0c171c"/>
  {extra_bg}
  {"".join(icon_rects)}
  {"".join(text_rects)}
</svg>
'''


def generate_github_addon_svg(cal: dict, extra: dict) -> str:
    all_days = extra.get("all_time_days")
    if all_days:
        total_contri = extra.get("all_time_contri", sum(d.get("count", 0) for d in all_days))
        active_days = sum(1 for d in all_days if d.get("count", 0) > 0)
        peak_day = max((d.get("count", 0) for d in all_days), default=0)
        counts = [d.get("count", 0) for d in all_days]
    else:
        flat_days = [d for w in cal.get("weeks", []) for d in w.get("contributionDays", [])]
        total_contri = cal.get("totalContributions", 0)
        active_days = sum(1 for d in flat_days if d.get("contributionCount", 0) > 0)
        peak_day = max((d.get("contributionCount", 0) for d in flat_days), default=0)
        counts = [d.get("contributionCount", 0) for d in flat_days]

    longest_streak = 0
    cur = 0
    for c in counts:
        if c > 0:
            cur += 1
            longest_streak = max(longest_streak, cur)
        else:
            cur = 0

    top_langs = extra.get("top_langs", [])
    short_names = {"Jupyter Notebook": "Jupyter"}
    parts = [short_names.get(name, name) for name, _ in top_langs[:4]]
    lang_str = " · ".join(parts) or "Python"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 196" width="100%">
  <style>
    .hdr {{ font-family: {MONO_FONT}; font-size: 11.5px; font-weight: 700; fill: #84b6cf; }}
    .lbl {{ font-family: {MONO_FONT}; font-size: 12px; font-weight: 700; fill: #8c98a6; }}
    .val {{ font-family: {MONO_FONT}; font-size: 13px; font-weight: 700; fill: #d8dee9; }}
  </style>

  <!-- Stepped Pixel Frame -->
  <rect x="4" y="0" width="392" height="196" fill="#2b3642"/>
  <rect x="0" y="4" width="400" height="188" fill="#2b3642"/>
  <rect x="4" y="4" width="392" height="188" fill="#121820"/>

  <!-- Header -->
  <rect x="4" y="4" width="392" height="26" fill="#182029"/>
  <rect x="4" y="30" width="392" height="2" fill="#2b3642"/>
  <rect x="14" y="12" width="10" height="10" fill="#8cc4a2"/>
  <text x="32" y="21" class="hdr">GITHUB ACTIVITY SUMMARY</text>
  <text x="384" y="21" text-anchor="end" class="lbl" style="fill: #afa2d4; font-size: 11px;">ALL-TIME</text>

  <!-- Key-Value Stat Rows -->
  <text x="18" y="54" class="lbl">All-Time Contributions</text>
  <text x="382" y="54" text-anchor="end" class="val" style="fill: #8cc4a2;">{total_contri}</text>
  <rect x="18" y="62" width="364" height="1" fill="#212c32"/>

  <text x="18" y="80" class="lbl">Public Repositories</text>
  <text x="382" y="80" text-anchor="end" class="val" style="fill: #84b6cf;">{extra.get("repos", 0)}</text>
  <rect x="18" y="88" width="364" height="1" fill="#212c32"/>

  <text x="18" y="106" class="lbl">Active Coding Days</text>
  <text x="382" y="106" text-anchor="end" class="val" style="fill: #afa2d4;">{active_days}</text>
  <rect x="18" y="114" width="364" height="1" fill="#212c32"/>

  <text x="18" y="132" class="lbl">Longest Streak / Peak Day</text>
  <text x="382" y="132" text-anchor="end" class="val" style="fill: #d4a07d;">{longest_streak}d / {peak_day} commits</text>
  <rect x="18" y="140" width="364" height="1" fill="#212c32"/>

  <text x="18" y="158" class="lbl">Total Forks / Followers</text>
  <text x="382" y="158" text-anchor="end" class="val" style="fill: #d4ba82;">{extra.get("forks", 0)} / {extra.get("followers", 0)}</text>
  <rect x="18" y="166" width="364" height="1" fill="#212c32"/>

  <text x="18" y="182" class="lbl">Primary Stack</text>
  <text x="382" y="182" text-anchor="end" class="val" style="fill: #a9c4d4; font-size: 11px;">{escape(lang_str)}</text>
</svg>
'''


def update_readme_pins(pins: list[dict]) -> None:
    if not os.path.exists(README_PATH):
        return
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    tiles = []
    for idx, repo in enumerate(pins):
        tiles.append(
            f'<p align="center">\n'
            f'  <a href="{escape(repo["url"])}">\n'
            f'    <img src="./assets/pin-{idx + 1}.svg" alt="{escape(repo["name"])}" width="100%" />\n'
            f'  </a>\n'
            f'</p>'
        )

    block = "<!-- PINNED_REPOS:START -->\n" + "\n".join(tiles) + "\n<!-- PINNED_REPOS:END -->"
    updated = re.sub(
        r"<!-- PINNED_REPOS:START -->.*?<!-- PINNED_REPOS:END -->",
        block,
        content,
        flags=re.DOTALL,
    )
    if updated != content:
        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(updated)


def update_readme_asset_versions(cache_tag: str) -> None:
    if not os.path.exists(README_PATH):
        return
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    base = f"https://raw.githubusercontent.com/{USERNAME}/{USERNAME}/main/assets/"
    pattern = re.compile(
        rf'(?:\./assets/|https://raw\.githubusercontent\.com/{re.escape(USERNAME)}/{re.escape(USERNAME)}/main/assets/)([A-Za-z0-9_.-]+\.svg)(?:\?v=[A-Za-z0-9_.-]+)?'
    )
    updated = pattern.sub(rf"{base}\1?v={cache_tag}", content)
    if updated != content:
        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(updated)


def main() -> None:
    os.makedirs(ASSETS_DIR, exist_ok=True)
    pins, cal, extra = fetch_github_data()

    with open(os.path.join(ASSETS_DIR, "pixel-greeting.svg"), "w", encoding="utf-8") as f:
        f.write(generate_pixel_greeting())

    if pins:
        for idx, repo in enumerate(pins[:6], start=1):
            with open(os.path.join(ASSETS_DIR, f"pin-{idx}.svg"), "w", encoding="utf-8") as f:
                f.write(generate_pin_svg(repo, idx - 1))
        update_readme_pins(pins[:6])

    with open(os.path.join(ASSETS_DIR, "pixel-heatmap.svg"), "w", encoding="utf-8") as f:
        f.write(generate_heatmap_svg(cal))

    quote, author = fetch_quote()
    with open(os.path.join(ASSETS_DIR, "pixel-quote.svg"), "w", encoding="utf-8") as f:
        f.write(generate_pixel_quote_svg(quote, author))

    views_count = fetch_komarev_views()
    with open(os.path.join(ASSETS_DIR, "btn-views.svg"), "w", encoding="utf-8") as f:
        f.write(generate_pixel_button_svg("VIEWS", "#6d5ce8", "views", "#ffffff", views_count))

    buttons = [
        ("btn-leetcode.svg", "LEETCODE", "#eba63f", "leetcode", "#0c171c"),
        ("btn-portfolio.svg", "PORTFOLIO", "#2ec4b6", "portfolio", "#0c171c"),
        ("btn-resume.svg", "RESUME", "#44b87c", "resume", "#ffffff"),
        ("btn-linkedin.svg", "LINKEDIN", "#3f7de0", "linkedin", "#ffffff"),
        ("btn-email.svg", "EMAIL", "#e65560", "email", "#ffffff"),
    ]
    for fname, lbl, clr, ikey, fg in buttons:
        with open(os.path.join(ASSETS_DIR, fname), "w", encoding="utf-8") as f:
            f.write(generate_pixel_button_svg(lbl, clr, ikey, fg))

    with open(os.path.join(ASSETS_DIR, "pixel-github-addon.svg"), "w", encoding="utf-8") as f:
        f.write(generate_github_addon_svg(cal, extra))

    headings = [
        ("heading-tech.svg", "TECH STACK", "#8d9bff", "tech"),
        ("heading-pins.svg", "PINNED REPOSITORIES", "#f05662", "pins"),
        ("heading-heatmap.svg", "CONTRIBUTION HEATMAP", "#3ee0cc", "heatmap"),
        ("heading-stats.svg", "GITHUB & LEETCODE STATS", "#f5c256", "stats"),
    ]
    for fname, htitle, hclr, hkey in headings:
        with open(os.path.join(ASSETS_DIR, fname), "w", encoding="utf-8") as f:
            f.write(generate_pixel_heading_svg(htitle, hclr, hkey))

    cache_tag = str(int(time.time()))
    update_readme_asset_versions(cache_tag)
    print(f"Generated pixel SVGs, headings, and all 6 pixel buttons (views={views_count}, {cal.get('totalContributions', 0)} contributions, v={cache_tag})")


if __name__ == "__main__":
    main()
