#!/usr/bin/env python3
"""Generate 8-bit pixel-art SVGs for greeting, pinned repos, and contribution heatmap."""

import html as html_lib
import json
import os
import random
import re
import textwrap
import urllib.request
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
    "Python": "#58a6ff",
    "TypeScript": "#a371f7",
    "JavaScript": "#f2cc60",
    "HTML": "#f778ba",
    "CSS": "#d2a8ff",
    "C++": "#f34b7d",
    "C": "#8b949e",
    "Java": "#ff7b72",
}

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


def fetch_github_data() -> tuple[list[dict], dict, dict]:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            following { totalCount }
            repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
              totalCount
              nodes {
                name
                url
                pushedAt
                stargazerCount
                forkCount
                primaryLanguage { name }
                languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
                  edges {
                    size
                    node { name color }
                  }
                }
                defaultBranchRef {
                  target {
                    ... on Commit {
                      history(first: 1) {
                        nodes { messageHeadline committedDate }
                      }
                    }
                  }
                }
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
                  primaryLanguage { name color }
                }
              }
            }
            contributionsCollection {
              totalPullRequestReviewContributions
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
        pins = []
        for node in user["pinnedItems"]["nodes"]:
            lang = (node.get("primaryLanguage") or {}).get("name") or "Code"
            pins.append(
                {
                    "name": node["name"],
                    "description": node.get("description") or "No description provided.",
                    "url": node["url"],
                    "stars": node.get("stargazerCount", 0),
                    "forks": node.get("forkCount", 0),
                    "language": lang,
                }
            )
        cal = user["contributionsCollection"]["contributionCalendar"]
        repo_nodes = user["repositories"]["nodes"]
        lang_counts = {}
        lang_bytes = {}
        latest_push = None
        for r in repo_nodes:
            l = (r.get("primaryLanguage") or {}).get("name")
            if l:
                lang_counts[l] = lang_counts.get(l, 0) + 1
            for edge in (r.get("languages") or {}).get("edges", []):
                lname = edge["node"]["name"]
                lang_bytes[lname] = lang_bytes.get(lname, 0) + edge["size"]
            if latest_push is None and r["name"] != USERNAME:
                hist = (((r.get("defaultBranchRef") or {}).get("target") or {}).get("history") or {}).get("nodes", [])
                msg = hist[0]["messageHeadline"] if hist else "Updated repository"
                dt = (hist[0]["committedDate"] if hist else r.get("pushedAt", ""))[:10]
                latest_push = {"repo": r["name"], "url": r["url"], "message": msg, "date": dt}
        extra = {
            "repos": user["repositories"]["totalCount"],
            "followers": user["followers"]["totalCount"],
            "forks": sum(r.get("forkCount", 0) for r in repo_nodes),
            "reviews": user["contributionsCollection"].get("totalPullRequestReviewContributions", 0),
            "top_langs": sorted(lang_counts.items(), key=lambda x: -x[1])[:4],
            "lang_bytes": sorted(lang_bytes.items(), key=lambda x: -x[1]),
            "latest_push": latest_push or {"repo": USERNAME, "url": f"https://github.com/{USERNAME}", "message": "Active", "date": ""},
        }
        try:
            all_hist = http_json(f"https://github-contributions-api.jogruber.de/v4/{USERNAME}")
            all_days = sorted(all_hist.get("contributions", []), key=lambda x: x["date"])
            extra["all_time_contri"] = sum(all_hist.get("total", {}).values())
            extra["all_time_days"] = all_days
        except Exception:
            pass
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

    lang_counts = {}
    lang_bytes = []
    repos_cnt, followers_cnt, forks_sum = 23, 3, 5
    latest_push = {
        "repo": "lecture-summarizer",
        "url": f"https://github.com/{USERNAME}/lecture-summarizer",
        "message": "Update ai_pipeline.py",
        "date": "2026-12-04",
    }
    try:
        u_info = http_json(f"https://api.github.com/users/{USERNAME}")
        repos_cnt = u_info.get("public_repos", 23)
        followers_cnt = u_info.get("followers", 3)
        all_repos = http_json(f"https://api.github.com/users/{USERNAME}/repos?sort=pushed&per_page=100")
        forks_sum = 0
        found_push = False
        for r in all_repos:
            if not r.get("fork"):
                forks_sum += r.get("forks_count", 0)
                l = r.get("language")
                if l:
                    lang_counts[l] = lang_counts.get(l, 0) + 1
                if not found_push and r["name"] != USERNAME:
                    found_push = True
                    try:
                        commits = http_json(f"https://api.github.com/repos/{USERNAME}/{r['name']}/commits?per_page=1")
                        msg = commits[0]["commit"]["message"].splitlines()[0] if commits else "Updated repository"
                    except Exception:
                        msg = "Updated repository"
                    latest_push = {
                        "repo": r["name"],
                        "url": r["html_url"],
                        "message": msg,
                        "date": (r.get("pushed_at") or "")[:10],
                    }
    except Exception:
        lang_counts = {"Python": 11, "TypeScript": 3, "C": 2, "Jupyter Notebook": 2}

    try:
        req = urllib.request.Request(
            f"https://github-stats-extended.vercel.app/api/top-langs/?username={USERNAME}&layout=compact&langs_count=8",
            headers={"User-Agent": "FANGxPC-PixelSync"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            lsvg = resp.read().decode("utf-8", "ignore")
        for m in re.finditer(r"([A-Za-z+# ]+)\s+([0-9.]+)%", lsvg):
            lang_bytes.append((m.group(1).strip(), int(float(m.group(2)) * 100)))
    except Exception:
        pass
    if not lang_bytes:
        lang_bytes = [
            ("Python", 7854),
            ("HTML", 984),
            ("JavaScript", 436),
            ("TypeScript", 370),
            ("CSS", 232),
            ("Jupyter Notebook", 58),
            ("C", 40),
            ("C++", 26),
        ]

    extra = {
        "repos": repos_cnt,
        "followers": followers_cnt,
        "forks": forks_sum,
        "reviews": 0,
        "top_langs": sorted(lang_counts.items(), key=lambda x: -x[1])[:4],
        "lang_bytes": sorted(lang_bytes, key=lambda x: -x[1]),
        "latest_push": latest_push,
    }
    try:
        all_hist = http_json(f"https://github-contributions-api.jogruber.de/v4/{USERNAME}")
        all_days = sorted(all_hist.get("contributions", []), key=lambda x: x["date"])
        extra["all_time_contri"] = sum(all_hist.get("total", {}).values())
        extra["all_time_days"] = all_days
    except Exception:
        pass

    raw_cal = http_json(f"https://github-contributions-api.jogruber.de/v4/{USERNAME}?y=last")
    days = raw_cal.get("contributions", [])
    total = raw_cal.get("total", {}).get("lastYear", sum(d.get("count", 0) for d in days))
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


def generate_pixel_greeting() -> str:
    text = "HEY! I'M MD SADIQUE IMAM"
    px = 4
    x_cursor = 14
    y_top = 10
    rects = []
    # Color segments: "HEY! " cyan, "I'M " purple, "MD SADIQUE IMAM" crisp white/pink highlight
    for idx, ch in enumerate(text):
        if ch == " ":
            x_cursor += 3 * px
            continue
        glyph = FONT_5X7.get(ch)
        if not glyph:
            continue
        if idx < 4:
            color = "#58a6ff"
        elif idx < 8:
            color = "#a371f7"
        else:
            color = "#e6edf3"
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    rects.append(
                        f'<rect x="{x_cursor + c * px}" y="{y_top + r * px}" width="{px}" height="{px}" fill="{color}"/>'
                    )
        x_cursor += 6 * px

    cursor_x = x_cursor + 2
    width = cursor_x + 28
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 48" width="{width}" height="48" shape-rendering="crispEdges">
  <style>
    .cur {{ animation: blink 1s steps(1, end) infinite; }}
    .sp1 {{ animation: tw 1.8s steps(2, end) infinite; }}
    .sp2 {{ animation: tw 1.8s steps(2, end) 0.9s infinite; }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes tw {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.2; }} }}
  </style>
  <rect x="2" y="4" width="4" height="4" fill="#f778ba" class="sp1"/>
  <rect x="{width - 10}" y="6" width="4" height="4" fill="#3fb950" class="sp2"/>
  {"".join(rects)}
  <rect x="{cursor_x}" y="{y_top}" width="10" height="{7 * px}" fill="#3fb950" class="cur"/>
</svg>
'''


def generate_pin_svg(repo: dict) -> str:
    name = repo["name"]
    lang = repo["language"]
    accent = LANG_COLORS.get(lang, "#3fb950")
    desc = " ".join((repo.get("description") or "").split())

    disp_name = name if len(name) <= 50 else name[:47] + "..."
    desc_lines = textwrap.wrap(desc, width=92)
    if len(desc_lines) > 2:
        desc_lines = desc_lines[:2]
        desc_lines[-1] = desc_lines[-1][:89].rstrip() + "..."

    dy = 58 if len(desc_lines) == 2 else 66
    desc_svg = []
    for dl in desc_lines:
        desc_svg.append(f'<text x="48" y="{dy}" class="desc">{escape(dl)}</text>')
        dy += 19

    h = 96
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 {h}" width="100%" shape-rendering="crispEdges">
  <style>
    .repo-name {{ font-family: 'Courier New', Courier, monospace; font-size: 16px; font-weight: 700; }}
    .desc {{ font-family: 'Courier New', Courier, monospace; font-size: 13px; font-weight: 600; fill: #d0d7de; }}
    .meta {{ font-family: 'Courier New', Courier, monospace; font-size: 13px; font-weight: 700; fill: #8b949e; }}
    .arrow {{ animation: nudge 1.4s steps(2, end) infinite; }}
    @keyframes nudge {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(2px); }} }}
  </style>

  <!-- Stepped Pixel Horizontal Tile -->
  <rect x="6" y="0" width="808" height="{h}" fill="#30363d"/>
  <rect x="0" y="6" width="820" height="{h - 12}" fill="#30363d"/>
  <rect x="4" y="4" width="812" height="{h - 8}" fill="#0d1117"/>
  <rect x="4" y="4" width="6" height="{h - 8}" fill="{accent}"/>

  <!-- Pixel Cartridge / Repo Icon -->
  <g transform="translate(18, 17)">
    <rect x="0" y="0" width="18" height="18" fill="#161b22"/>
    <rect x="2" y="2" width="14" height="10" fill="{accent}"/>
    <rect x="6" y="5" width="6" height="5" fill="#0d1117"/>
    <rect x="3" y="14" width="12" height="2" fill="#8b949e"/>
  </g>

  <!-- Repo Title -->
  <text x="48" y="31" class="repo-name" fill="{accent}">{escape(disp_name)}</text>

  <!-- Right-Aligned Pixel Telemetry -->
  <rect x="574" y="21" width="9" height="9" fill="{accent}"/>
  <text x="590" y="30" class="meta" style="fill: #e6edf3;">{escape(lang)}</text>

  <rect x="692" y="21" width="9" height="9" fill="#f2cc60"/>
  <rect x="694" y="23" width="5" height="5" fill="#fff8c5"/>
  <text x="708" y="30" class="meta">{repo["stars"]}</text>

  <rect x="742" y="21" width="3" height="9" fill="#a371f7"/>
  <rect x="748" y="21" width="3" height="6" fill="#a371f7"/>
  <rect x="745" y="24" width="3" height="2" fill="#a371f7"/>
  <text x="756" y="30" class="meta">{repo["forks"]}</text>

  <!-- Pixel Open Arrow (outer translate, inner CSS animation) -->
  <g transform="translate(792, 20)">
    <g class="arrow">
      <rect x="0" y="0" width="3" height="10" fill="#58a6ff"/>
      <rect x="3" y="2" width="3" height="6" fill="#58a6ff"/>
      <rect x="6" y="4" width="3" height="2" fill="#58a6ff"/>
    </g>
  </g>

  <!-- Subtle Horizontal Rule & Full Brief Description -->
  <rect x="48" y="39" width="756" height="1" fill="#161b22"/>
  {"".join(desc_svg)}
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
    cell = 11
    gap = 3
    start_x = 38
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
            cls = ' class="peak"' if lvl == "FOURTH_QUARTILE" else ""
            cells_svg.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{color}"{cls}/>')

    width = 820
    height = 192
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" shape-rendering="crispEdges">
  <style>
    .hdr {{ font-family: 'Courier New', Courier, monospace; font-size: 12px; font-weight: 700; letter-spacing: 1px; }}
    .lbl {{ font-family: 'Courier New', Courier, monospace; font-size: 10px; font-weight: 700; fill: #8b949e; }}
    .peak {{ animation: pulse 2.2s steps(2, end) infinite; }}
    @keyframes pulse {{ 0%, 100% {{ fill: #39d353; }} 50% {{ fill: #7ee787; }} }}
  </style>

  <!-- Stepped Pixel Frame -->
  <rect x="8" y="0" width="804" height="{height}" fill="#30363d"/>
  <rect x="0" y="8" width="{width}" height="{height - 16}" fill="#30363d"/>
  <rect x="8" y="4" width="804" height="{height - 8}" fill="#161b22"/>
  <rect x="4" y="8" width="{width - 8}" height="{height - 16}" fill="#161b22"/>
  <rect x="12" y="12" width="796" height="{height - 24}" fill="#0d1117"/>

  <!-- Title Strip -->
  <rect x="12" y="12" width="796" height="24" fill="#161b22"/>
  <rect x="12" y="36" width="796" height="2" fill="#30363d"/>
  <rect x="24" y="19" width="10" height="10" fill="#39d353"/>
  <text x="44" y="28" class="hdr" fill="#3fb950">CONTRIBUTION_MATRIX.DAT</text>
  <text x="794" y="28" text-anchor="end" class="hdr" fill="#c9d1d9">{total} CONTRIBUTIONS (LAST 12M)</text>

  <!-- Day Labels -->
  <text x="18" y="81" class="lbl">MON</text>
  <text x="18" y="109" class="lbl">WED</text>
  <text x="18" y="137" class="lbl">FRI</text>

  {"".join(month_labels)}
  {"".join(cells_svg)}

  <!-- Legend -->
  <text x="652" y="172" class="lbl">LESS</text>
  <rect x="684" y="163" width="10" height="10" fill="#161b22"/>
  <rect x="698" y="163" width="10" height="10" fill="#0e4429"/>
  <rect x="712" y="163" width="10" height="10" fill="#006d32"/>
  <rect x="726" y="163" width="10" height="10" fill="#26a641"/>
  <rect x="740" y="163" width="10" height="10" fill="#39d353"/>
  <text x="756" y="172" class="lbl">MORE</text>
</svg>
'''


def generate_extra_stats_svg(cal: dict, extra: dict) -> str:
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
    parts = [f"{short_names.get(name, name)} ({cnt})" for name, cnt in top_langs[:4]]
    lang_str = ""
    for p in parts:
        candidate = f"{lang_str} · {p}" if lang_str else p
        if len(candidate) <= 50:
            lang_str = candidate
    lang_str = lang_str or "Python"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 208" width="100%" shape-rendering="crispEdges">
  <style>
    .hdr {{ font-family: 'Courier New', Courier, monospace; font-size: 12px; font-weight: 700; letter-spacing: 1px; fill: #58a6ff; }}
    .lbl {{ font-family: 'Courier New', Courier, monospace; font-size: 11px; font-weight: 700; fill: #8b949e; }}
    .val {{ font-family: 'Courier New', Courier, monospace; font-size: 15px; font-weight: 700; fill: #e6edf3; }}
    .sub {{ font-family: 'Courier New', Courier, monospace; font-size: 10px; font-weight: 700; fill: #c9d1d9; }}
    .dot {{ animation: glow 2s steps(2, end) infinite; }}
    @keyframes glow {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
  </style>

  <!-- Stepped Pixel Frame -->
  <rect x="4" y="0" width="392" height="208" fill="#30363d"/>
  <rect x="0" y="4" width="400" height="200" fill="#30363d"/>
  <rect x="4" y="4" width="392" height="200" fill="#0d1117"/>

  <!-- Top Bar -->
  <rect x="4" y="4" width="392" height="26" fill="#161b22"/>
  <rect x="4" y="30" width="392" height="2" fill="#30363d"/>
  <rect x="14" y="12" width="10" height="10" fill="#3fb950" class="dot"/>
  <text x="32" y="21" class="hdr">TELEMETRY_EXTRA.DAT</text>
  <text x="384" y="21" text-anchor="end" class="lbl" style="fill: #a371f7;">ALL-TIME</text>

  <!-- 2x3 Pixel Stat Tiles -->
  <rect x="14" y="42" width="118" height="48" fill="#161b22"/>
  <rect x="14" y="42" width="3" height="48" fill="#3fb950"/>
  <text x="24" y="59" class="lbl">TOTAL CONTRI</text>
  <text x="24" y="80" class="val" style="fill: #3fb950;">{total_contri}</text>

  <rect x="141" y="42" width="118" height="48" fill="#161b22"/>
  <rect x="141" y="42" width="3" height="48" fill="#a371f7"/>
  <text x="151" y="59" class="lbl">ACTIVE DAYS</text>
  <text x="151" y="80" class="val" style="fill: #a371f7;">{active_days}</text>

  <rect x="268" y="42" width="118" height="48" fill="#161b22"/>
  <rect x="268" y="42" width="3" height="48" fill="#f778ba"/>
  <text x="278" y="59" class="lbl">PEAK DAY</text>
  <text x="278" y="80" class="val" style="fill: #f778ba;">{peak_day} commits</text>

  <rect x="14" y="100" width="118" height="48" fill="#161b22"/>
  <rect x="14" y="100" width="3" height="48" fill="#58a6ff"/>
  <text x="24" y="117" class="lbl">LONGEST STREAK</text>
  <text x="24" y="138" class="val" style="fill: #58a6ff;">{longest_streak} days</text>

  <rect x="141" y="100" width="118" height="48" fill="#161b22"/>
  <rect x="141" y="100" width="3" height="48" fill="#f2cc60"/>
  <text x="151" y="117" class="lbl">REPOSITORIES</text>
  <text x="151" y="138" class="val" style="fill: #f2cc60;">{extra.get("repos", 0)}</text>

  <rect x="268" y="100" width="118" height="48" fill="#161b22"/>
  <rect x="268" y="100" width="3" height="48" fill="#79c0ff"/>
  <text x="278" y="117" class="lbl">TOTAL FORKS</text>
  <text x="278" y="138" class="val" style="fill: #79c0ff;">{extra.get("forks", 0)}</text>

  <!-- Bottom Top Languages Bar -->
  <rect x="14" y="160" width="372" height="32" fill="#161b22"/>
  <rect x="14" y="160" width="3" height="32" fill="#58a6ff"/>
  <text x="24" y="180" class="sub">TOP: {escape(lang_str)}</text>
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
    lines = textwrap.wrap(quote, width=82)[:3]
    if len(textwrap.wrap(quote, width=82)) > 3:
        lines[-1] = lines[-1][:78].rstrip() + "..."

    line_svgs = []
    y = 54
    for ln in lines:
        line_svgs.append(f'<text x="128" y="{y}" class="q-text">{escape(ln)}</text>')
        y += 17

    height = 122
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 {height}" width="100%" shape-rendering="crispEdges">
  <style>
    .hdr {{ font-family: 'Courier New', Courier, monospace; font-size: 11px; font-weight: 700; letter-spacing: 1px; fill: #a371f7; }}
    .q-text {{ font-family: 'Courier New', Courier, monospace; font-size: 13px; font-weight: 700; fill: #e6edf3; }}
    .author {{ font-family: 'Courier New', Courier, monospace; font-size: 12px; font-weight: 700; fill: #58a6ff; }}
    .eye {{ animation: blinkEye 2.6s steps(1, end) infinite; }}
    .tri {{ animation: bounce 1s steps(2, end) infinite; }}
    @keyframes blinkEye {{ 0%, 88%, 100% {{ opacity: 1; }} 90%, 96% {{ opacity: 0.15; }} }}
    @keyframes bounce {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(3px); }} }}
  </style>

  <!-- Stepped Pixel RPG Dialogue Frame -->
  <rect x="8" y="0" width="804" height="{height}" fill="#30363d"/>
  <rect x="0" y="8" width="820" height="{height - 16}" fill="#30363d"/>
  <rect x="8" y="4" width="804" height="{height - 8}" fill="#161b22"/>
  <rect x="4" y="8" width="812" height="{height - 16}" fill="#161b22"/>
  <rect x="12" y="12" width="796" height="{height - 24}" fill="#0d1117"/>

  <!-- Corner Pixel Rivets -->
  <rect x="16" y="16" width="6" height="6" fill="#a371f7"/>
  <rect x="798" y="16" width="6" height="6" fill="#a371f7"/>
  <rect x="16" y="{height - 22}" width="6" height="6" fill="#58a6ff"/>
  <rect x="798" y="{height - 22}" width="6" height="6" fill="#58a6ff"/>

  <!-- Left Pixel Open Tome / Grimoire Portrait (no robot/space theme) -->
  <rect x="26" y="24" width="74" height="74" fill="#30363d"/>
  <rect x="28" y="26" width="70" height="70" fill="#161b22"/>
  <g transform="translate(37, 37)">
    <!-- Book Cover -->
    <rect x="2" y="10" width="48" height="32" fill="#a371f7"/>
    <rect x="4" y="6" width="21" height="32" fill="#e6edf3"/>
    <rect x="27" y="6" width="21" height="32" fill="#c9d1d9"/>
    <rect x="25" y="8" width="2" height="32" fill="#6e40c9"/>
    <!-- Pixel Text Lines on Pages -->
    <rect x="7" y="12" width="14" height="3" fill="#58a6ff"/>
    <rect x="7" y="18" width="12" height="3" fill="#8b949e"/>
    <rect x="7" y="24" width="14" height="3" fill="#8b949e"/>
    <rect x="30" y="12" width="14" height="3" fill="#f778ba"/>
    <rect x="30" y="18" width="12" height="3" fill="#8b949e"/>
    <rect x="30" y="24" width="14" height="3" fill="#3fb950"/>
    <!-- Glowing Bookmark Spark -->
    <rect x="23" y="0" width="6" height="4" fill="#f2cc60" class="eye"/>
  </g>

  <!-- Dialogue Header -->
  <text x="116" y="30" class="hdr">WISDOM_LOG.MD // DAILY BYTE</text>
  <rect x="116" y="35" width="676" height="1" fill="#21262d"/>

  <!-- Pixel Open Quote Sprite -->
  <rect x="114" y="46" width="4" height="8" fill="#f778ba"/>
  <rect x="120" y="46" width="4" height="8" fill="#f778ba"/>

  {"".join(line_svgs)}

  <!-- Author & Bouncing Next Triangle (outer translate, inner CSS animation) -->
  <text x="768" y="102" text-anchor="end" class="author">- {escape(author)}</text>
  <g transform="translate(778, 92)">
    <g class="tri">
      <rect x="0" y="0" width="10" height="3" fill="#3fb950"/>
      <rect x="2" y="3" width="6" height="3" fill="#3fb950"/>
      <rect x="4" y="6" width="2" height="2" fill="#3fb950"/>
    </g>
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
    px = 2
    icon_rows = HEADING_ICONS[icon_key]
    icon_rects = []
    for r, row in enumerate(icon_rows):
        for c, bit in enumerate(row):
            if bit == "1":
                clr = "#79c0ff" if (icon_key == "pins" and r >= 5 and c <= 3) else accent
                icon_rects.append(
                    f'<rect x="{2 + c * 2}" y="{6 + r * 2}" width="2" height="2" fill="{clr}"/>'
                )

    cx = 28
    ty = 7
    text_rects = []
    for ch in title.upper():
        if ch == " ":
            cx += 3 * px
            continue
        glyph = FONT_5X7.get(ch)
        if not glyph:
            continue
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    text_rects.append(
                        f'<rect x="{cx + c * px}" y="{ty + r * px}" width="{px}" height="{px}" fill="#e6edf3"/>'
                    )
        cx += 5 * px + 1

    bar_w = min(cx + 4, 420)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 32" width="100%" shape-rendering="crispEdges">
  <style>
    .dot {{ animation: gl 2s steps(2, end) infinite; }}
    @keyframes gl {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
  </style>
  {"".join(icon_rects)}
  {"".join(text_rects)}
  <rect x="0" y="27" width="820" height="2" fill="#21262d"/>
  <rect x="0" y="27" width="{bar_w}" height="2" fill="{accent}"/>
  <rect x="812" y="25" width="6" height="6" fill="{accent}" class="dot"/>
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
    text_rects = []
    cx = text_x
    for ch in label.upper():
        glyph = FONT_5X7.get(ch)
        if not glyph:
            cx += 3 * px
            continue
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    text_rects.append(
                        f'<rect x="{cx + c * px}" y="{text_y + r * px}" width="{px}" height="{px}" fill="#e6edf3"/>'
                    )
        cx += 5 * px + 1

    extra_bg = ""
    shadow_w = 0
    if right_text:
        cx += 4
        rbox_x = cx
        rx = cx + 6
        for ch in right_text.upper():
            glyph = FONT_5X7.get(ch)
            if not glyph:
                rx += 3 * px
                continue
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "1":
                        text_rects.append(
                            f'<rect x="{rx + c * px}" y="{text_y + r * px}" width="{px}" height="{px}" fill="#ffffff"/>'
                        )
            rx += 5 * px + 1
        total_w = rx + 6
        shadow_w = rbox_x - icon_box_w
        extra_bg = f'<rect x="{rbox_x}" y="2" width="{total_w - rbox_x - 2}" height="24" fill="{accent}"/>'
    else:
        total_w = cx + 6
        shadow_w = total_w - icon_box_w - 2

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} 28" width="{total_w}" height="28" shape-rendering="crispEdges">
  <!-- Stepped 8-bit Pixel Button Frame -->
  <rect x="2" y="0" width="{total_w - 4}" height="28" fill="{accent}"/>
  <rect x="0" y="2" width="{total_w}" height="24" fill="{accent}"/>
  <rect x="2" y="2" width="{icon_box_w - 2}" height="24" fill="{accent}"/>
  <rect x="{icon_box_w}" y="2" width="{total_w - icon_box_w - 2}" height="24" fill="#161b22"/>
  <rect x="{icon_box_w}" y="24" width="{shadow_w}" height="2" fill="#0d1117"/>
  {extra_bg}
  {"".join(icon_rects)}
  {"".join(text_rects)}
</svg>
'''


def generate_pixel_pulse_svg(latest_push: dict) -> str:
    repo = latest_push.get("repo", USERNAME)
    msg = " ".join((latest_push.get("message") or "Updated repository").split())
    dt = latest_push.get("date", "")
    summary = f"{USERNAME}/{repo}  •  {msg}"
    if len(summary) > 68:
        summary = summary[:65].rstrip() + "..."

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 44" width="100%" shape-rendering="crispEdges">
  <style>
    .tag {{ font-family: 'Courier New', Courier, monospace; font-size: 11px; font-weight: 700; fill: #3fb950; letter-spacing: 0.5px; }}
    .txt {{ font-family: 'Courier New', Courier, monospace; font-size: 12px; font-weight: 700; fill: #e6edf3; }}
    .dt {{ font-family: 'Courier New', Courier, monospace; font-size: 11px; font-weight: 700; fill: #8b949e; }}
    .led {{ animation: pulse 1.4s steps(2, end) infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
  </style>
  <rect x="6" y="0" width="808" height="44" fill="#30363d"/>
  <rect x="0" y="6" width="820" height="32" fill="#30363d"/>
  <rect x="4" y="4" width="812" height="36" fill="#0d1117"/>
  <rect x="4" y="4" width="6" height="36" fill="#3fb950"/>

  <rect x="20" y="17" width="10" height="10" fill="#3fb950" class="led"/>
  <text x="38" y="26" class="tag">LATEST PUSH:</text>
  <text x="136" y="26" class="txt">{escape(summary)}</text>
  <text x="802" y="26" text-anchor="end" class="dt">{escape(dt)}</text>
</svg>
'''


def generate_pixel_langs_svg(lang_bytes: list[tuple[str, int]]) -> str:
    total_bytes = sum(sz for _, sz in lang_bytes) or 1
    top = lang_bytes[:5]
    other_bytes = sum(sz for _, sz in lang_bytes[5:])
    items = list(top)
    if other_bytes > 0:
        items.append(("Other", other_bytes))

    palette = {
        "Python": "#58a6ff",
        "HTML": "#f778ba",
        "JavaScript": "#f2cc60",
        "TypeScript": "#a371f7",
        "CSS": "#d2a8ff",
        "Jupyter Notebook": "#ff7b72",
        "C": "#3fb950",
        "C++": "#f34b7d",
        "Other": "#8b949e",
    }
    short = {"Jupyter Notebook": "Jupyter"}

    total_blocks = 97
    block_langs = []
    for idx, (lname, sz) in enumerate(items):
        cnt = max(1, round((sz / total_bytes) * total_blocks))
        block_langs.extend([lname] * cnt)
    while len(block_langs) < total_blocks and items:
        block_langs.append(items[0][0])
    block_langs = block_langs[:total_blocks]

    bar_rects = []
    for bi, lname in enumerate(block_langs):
        bx = 20 + bi * 8
        clr = palette.get(lname, "#58a6ff")
        bar_rects.append(f'<rect x="{bx}" y="44" width="6" height="14" fill="{clr}"/>')

    legend_svg = []
    lx = 20
    for lname, sz in items:
        pct = (sz / total_bytes) * 100
        disp = short.get(lname, lname)
        clr = palette.get(lname, "#58a6ff")
        label = f"{disp} {pct:.1f}%"
        legend_svg.append(f'<rect x="{lx}" y="70" width="8" height="8" fill="{clr}"/>')
        legend_svg.append(f'<text x="{lx + 12}" y="78" class="lgd">{escape(label)}</text>')
        lx += 18 + len(label) * 6.8 + 10

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 96" width="100%" shape-rendering="crispEdges">
  <style>
    .hdr {{ font-family: 'Courier New', Courier, monospace; font-size: 12px; font-weight: 700; letter-spacing: 1px; fill: #58a6ff; }}
    .sub {{ font-family: 'Courier New', Courier, monospace; font-size: 11px; font-weight: 700; fill: #8b949e; }}
    .lgd {{ font-family: 'Courier New', Courier, monospace; font-size: 11px; font-weight: 700; fill: #c9d1d9; }}
  </style>
  <rect x="8" y="0" width="804" height="96" fill="#30363d"/>
  <rect x="0" y="8" width="820" height="80" fill="#30363d"/>
  <rect x="8" y="4" width="804" height="88" fill="#161b22"/>
  <rect x="4" y="8" width="812" height="80" fill="#161b22"/>
  <rect x="12" y="12" width="796" height="72" fill="#0d1117"/>

  <rect x="12" y="12" width="796" height="24" fill="#161b22"/>
  <rect x="12" y="36" width="796" height="2" fill="#30363d"/>
  <rect x="20" y="19" width="10" height="10" fill="#58a6ff"/>
  <text x="38" y="28" class="hdr">LANGUAGE_MATRIX.BIN</text>
  <text x="798" y="28" text-anchor="end" class="sub">CODEBASE COMPOSITION</text>

  {"".join(bar_rects)}
  {"".join(legend_svg)}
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

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 196" width="100%" shape-rendering="crispEdges">
  <style>
    .hdr {{ font-family: 'Courier New', Courier, monospace; font-size: 12px; font-weight: 700; letter-spacing: 1px; fill: #58a6ff; }}
    .lbl {{ font-family: 'Courier New', Courier, monospace; font-size: 12px; font-weight: 700; fill: #8b949e; }}
    .val {{ font-family: 'Courier New', Courier, monospace; font-size: 13px; font-weight: 700; fill: #e6edf3; }}
    .dot {{ animation: gl 2s steps(2, end) infinite; }}
    @keyframes gl {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
  </style>

  <!-- Stepped Pixel Frame -->
  <rect x="4" y="0" width="392" height="196" fill="#30363d"/>
  <rect x="0" y="4" width="400" height="188" fill="#30363d"/>
  <rect x="4" y="4" width="392" height="188" fill="#0d1117"/>

  <!-- Header -->
  <rect x="4" y="4" width="392" height="26" fill="#161b22"/>
  <rect x="4" y="30" width="392" height="2" fill="#30363d"/>
  <rect x="14" y="12" width="10" height="10" fill="#3fb950" class="dot"/>
  <text x="32" y="21" class="hdr">GITHUB ACTIVITY SUMMARY</text>
  <text x="384" y="21" text-anchor="end" class="lbl" style="fill: #a371f7; font-size: 11px;">ALL-TIME</text>

  <!-- Key-Value Stat Rows -->
  <text x="18" y="54" class="lbl">All-Time Contributions</text>
  <text x="382" y="54" text-anchor="end" class="val" style="fill: #3fb950;">{total_contri}</text>
  <rect x="18" y="62" width="364" height="1" fill="#161b22"/>

  <text x="18" y="80" class="lbl">Public Repositories</text>
  <text x="382" y="80" text-anchor="end" class="val" style="fill: #58a6ff;">{extra.get("repos", 0)}</text>
  <rect x="18" y="88" width="364" height="1" fill="#161b22"/>

  <text x="18" y="106" class="lbl">Active Coding Days</text>
  <text x="382" y="106" text-anchor="end" class="val" style="fill: #a371f7;">{active_days}</text>
  <rect x="18" y="114" width="364" height="1" fill="#161b22"/>

  <text x="18" y="132" class="lbl">Longest Streak / Peak Day</text>
  <text x="382" y="132" text-anchor="end" class="val" style="fill: #f778ba;">{longest_streak}d / {peak_day} commits</text>
  <rect x="18" y="140" width="364" height="1" fill="#161b22"/>

  <text x="18" y="158" class="lbl">Total Forks / Followers</text>
  <text x="382" y="158" text-anchor="end" class="val" style="fill: #f2cc60;">{extra.get("forks", 0)} / {extra.get("followers", 0)}</text>
  <rect x="18" y="166" width="364" height="1" fill="#161b22"/>

  <text x="18" y="182" class="lbl">Primary Stack</text>
  <text x="382" y="182" text-anchor="end" class="val" style="fill: #79c0ff; font-size: 11px;">{escape(lang_str)}</text>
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


def update_readme_pulse(latest_push: dict) -> None:
    if not os.path.exists(README_PATH):
        return
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    block = (
        f'<!-- PULSE:START -->\n'
        f'<p align="center">\n'
        f'  <a href="{escape(latest_push["url"])}">\n'
        f'    <img src="./assets/pixel-pulse.svg" alt="Latest Push Pulse" width="100%" />\n'
        f'  </a>\n'
        f'</p>\n'
        f'<!-- PULSE:END -->'
    )
    updated = re.sub(
        r"<!-- PULSE:START -->.*?<!-- PULSE:END -->",
        block,
        content,
        flags=re.DOTALL,
    )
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
                f.write(generate_pin_svg(repo))
        update_readme_pins(pins[:6])

    with open(os.path.join(ASSETS_DIR, "pixel-heatmap.svg"), "w", encoding="utf-8") as f:
        f.write(generate_heatmap_svg(cal))

    quote, author = fetch_quote()
    with open(os.path.join(ASSETS_DIR, "pixel-quote.svg"), "w", encoding="utf-8") as f:
        f.write(generate_pixel_quote_svg(quote, author))

    views_count = fetch_komarev_views()
    with open(os.path.join(ASSETS_DIR, "btn-views.svg"), "w", encoding="utf-8") as f:
        f.write(generate_pixel_button_svg("VIEWS", "#7c3aed", "views", "#ffffff", views_count))

    buttons = [
        ("btn-leetcode.svg", "LEETCODE", "#FFA116", "leetcode", "#0d1117"),
        ("btn-portfolio.svg", "PORTFOLIO", "#00B4D8", "portfolio", "#0d1117"),
        ("btn-resume.svg", "RESUME", "#2EA043", "resume", "#ffffff"),
        ("btn-linkedin.svg", "LINKEDIN", "#0A66C2", "linkedin", "#ffffff"),
        ("btn-email.svg", "EMAIL", "#EA4335", "email", "#ffffff"),
    ]
    for fname, lbl, clr, ikey, fg in buttons:
        with open(os.path.join(ASSETS_DIR, fname), "w", encoding="utf-8") as f:
            f.write(generate_pixel_button_svg(lbl, clr, ikey, fg))

    with open(os.path.join(ASSETS_DIR, "pixel-github-addon.svg"), "w", encoding="utf-8") as f:
        f.write(generate_github_addon_svg(cal, extra))

    headings = [
        ("heading-tech.svg", "TECH STACK", "#a371f7", "tech"),
        ("heading-pins.svg", "PINNED REPOSITORIES", "#ff7b72", "pins"),
        ("heading-heatmap.svg", "CONTRIBUTION HEATMAP", "#3fb950", "heatmap"),
        ("heading-stats.svg", "GITHUB & LEETCODE STATS", "#58a6ff", "stats"),
    ]
    for fname, htitle, hclr, hkey in headings:
        with open(os.path.join(ASSETS_DIR, fname), "w", encoding="utf-8") as f:
            f.write(generate_pixel_heading_svg(htitle, hclr, hkey))

    print(f"Generated pixel SVGs, headings, and all 6 pixel buttons (views={views_count}, {cal.get('totalContributions', 0)} contributions)")


if __name__ == "__main__":
    main()
