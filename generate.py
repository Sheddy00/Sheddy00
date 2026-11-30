"""Génère les images SVG du README de profil : terminal, calendrier de contributions, boutons.

Couleurs et style repris du portfolio (src/index.css) : fond #07050f, néon rose / violet / bleu.
Usage : python3 generate.py   (écrit dans assets/)

Le calendrier de contributions est lu dans l'API GraphQL de GitHub : jeton dans GITHUB_TOKEN
(fourni par la GitHub Action) ou, en local, celui de la commande `gh`.
"""
import json
import os
import subprocess
import urllib.request
from datetime import date, timedelta
from html import escape
from pathlib import Path

OUT = Path(__file__).parent / "assets"

BG, SURFACE, SURFACE_2, LINE = "#07050f", "#0d0a1a", "#151127", "#2a2147"
FG, MUTED = "#f1ecff", "#9a93b8"
PINK, VIOLET, BLUE = "#ff2d95", "#a742ff", "#2f7dff"
SOFT_PINK, SOFT_VIOLET, SOFT_BLUE = "#ff4fb0", "#c77dff", "#4cc9ff"
KEY, STRING = "#ff7b72", "#a5d6ff"
MONO = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SANS = "'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif"

NEON_DEFS = f"""
  <linearGradient id="neon" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{PINK}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{BLUE}"/>
  </linearGradient>
  <filter id="glow" x="-10%" y="-10%" width="120%" height="120%">
    <feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>"""


def window(width, height, title, body, extra_style=""):
    """Fenêtre de terminal avec bordure néon, comme TerminalWindow du portfolio."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">
<defs>{NEON_DEFS}</defs>
<style>
  .mono {{ font-family: {MONO}; }} .sans {{ font-family: {SANS}; }}{extra_style}
</style>
<rect x="6" y="6" width="{width - 12}" height="{height - 12}" rx="12" fill="{SURFACE}" stroke="url(#neon)" stroke-width="2" filter="url(#glow)" opacity=".55"/>
<rect x="6" y="6" width="{width - 12}" height="{height - 12}" rx="12" fill="{SURFACE}" stroke="url(#neon)" stroke-width="1.5"/>
<path d="M7 42 V18 a11 11 0 0 1 11 -11 H{width - 18} a11 11 0 0 1 11 11 V42 Z" fill="{SURFACE_2}"/>
<line x1="7" y1="42" x2="{width - 7}" y2="42" stroke="{LINE}"/>
<circle cx="28" cy="24.5" r="6" fill="#ff5f56"/><circle cx="48" cy="24.5" r="6" fill="#ffbd2e"/><circle cx="68" cy="24.5" r="6" fill="#27c93f"/>
<text x="88" y="29" class="mono" font-size="13" fill="{MUTED}">{escape(title)}</text>
{body}
</svg>
"""


def span(text, color, weight=None):
    w = f' font-weight="{weight}"' if weight else ""
    return f'<tspan fill="{color}"{w}>{escape(text)}</tspan>'


def prompt(command):
    return (span("sheddy", SOFT_PINK, 600) + span("@", MUTED) + span("portfolio", SOFT_BLUE, 600)
            + span(":~$ ", FG) + span(command, FG))


def json_line(indent, key, values, last=False):
    items = span(", ", FG).join(span(f'"{v}"', STRING) for v in values)
    return span(indent, FG) + span(f'"{key}"', KEY) + span(": [", FG) + items + span("]" + ("" if last else ","), FG)


def terminal():
    lines = [
        prompt("whoami"),
        span("Sheddy Maherison", FG, 700) + span(" — Développeur Java · Antananarivo, Madagascar", MUTED),
        "",
        prompt("cat about.md"),
        span("Logique métier, API REST et langages dédiés avec ANTLR4,", FG),
        span("du code testé jusqu'au déploiement.", FG),
        span("Plus d'un an d'alternance chez ", MUTED) + span("Numer Madagascar", SOFT_VIOLET, 600)
        + span(" · Licence Informatique ", MUTED) + span("HEI", SOFT_VIOLET, 600),
        "",
        prompt("cat stack.json"),
        span("{", FG),
        json_line("  ", "java", ["Java 21", "Spring Boot", "Spring Security", "JPA / Hibernate", "ANTLR4"]),
        json_line("  ", "data", ["PostgreSQL", "Neon", "Flyway", "JDBC"]),
        json_line("  ", "qa", ["JUnit 5", "Mockito", "JaCoCo", "GitHub Actions", "AWS S3"], last=True),
        span("}", FG),
        "",
        prompt("") + f'<tspan class="cursor" fill="{SOFT_PINK}">█</tspan>',
    ]
    top, step = 72, 23
    height = top + step * (len(lines) - 1) + 34
    body, styles = [], []
    for i, content in enumerate(lines):
        if not content:
            continue
        delay = 0.25 + i * 0.22
        styles.append(f"  .l{i} {{ animation: in .35s ease-out {delay:.2f}s both; }}")
        body.append(f'<text x="28" y="{top + i * step}" class="mono l{i}" font-size="14.5" xml:space="preserve">{content}</text>')
    cursor_delay = 0.25 + (len(lines) - 1) * 0.22 + 0.4
    style = "\n" + "\n".join(styles) + f"""
  @keyframes in {{ from {{ opacity: 0; transform: translateX(-6px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes blink {{ 50% {{ fill-opacity: 0; }} }}
  .cursor {{ animation: blink 1.1s steps(1) {cursor_delay:.2f}s infinite; }}
  @media (prefers-reduced-motion: reduce) {{ text, .cursor {{ animation: none !important; }} }}"""
    return window(860, height, "~/sheddy — zsh", "\n".join(body), style)


LOGIN = "Sheddy00"
LEVELS = {  # du plus discret au plus intense : rose → violet → bleu néon
    "NONE": SURFACE_2, "FIRST_QUARTILE": "#8a2468", "SECOND_QUARTILE": SOFT_PINK,
    "THIRD_QUARTILE": VIOLET, "FOURTH_QUARTILE": SOFT_BLUE,
}
MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
# langages de programmation seulement (pas HTML / CSS / Shell) pour le décompte des dépôts
LANGUAGES = {"Java", "Kotlin", "Python", "TypeScript", "JavaScript", "C", "C++", "C#", "Go", "Rust", "OCaml", "Fortran", "PHP"}

QUERY = """query($login: String!) { user(login: $login) {
  contributionsCollection { contributionCalendar { totalContributions
    weeks { contributionDays { date contributionCount contributionLevel } } } }
  repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
    nodes { primaryLanguage { name } } } } }"""


def github_token():
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        return token
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def fetch_activity(token):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def streaks(days):
    """Série record et série en cours (jours consécutifs avec au moins une contribution)."""
    best = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        best = max(best, run)
    current = 0
    for day in reversed(days):
        if day["contributionCount"]:
            current += 1
        elif current or day["date"] != days[-1]["date"]:  # aujourd'hui peut encore être vide
            break
    return best, current


def contributions(user):
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = calendar["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    active = sum(1 for day in days if day["contributionCount"])
    best, current = streaks(days)
    repo_languages = {}
    for repo in user["repositories"]["nodes"]:
        name = (repo["primaryLanguage"] or {}).get("name")
        if name in LANGUAGES:
            repo_languages[name] = repo_languages.get(name, 0) + 1
    top = sorted(repo_languages.items(), key=lambda item: -item[1])[:4]

    cell, gap = 11, 3
    x0, y0 = 66, 116
    body = [f'<text x="28" y="72" class="mono" font-size="14.5" xml:space="preserve">'
            f'{prompt("git log --stats --since=\"1 year ago\"")}</text>']
    # jours de la semaine (la colonne commence le dimanche)
    for row, label in ((1, "lun"), (3, "mer"), (5, "ven")):
        body.append(f'<text x="28" y="{y0 + row * (cell + gap) + 9}" class="mono" font-size="10.5" fill="{MUTED}">{label}</text>')
    last_month = None
    for col, week in enumerate(weeks):
        x = x0 + col * (cell + gap)
        first = date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != last_month and first.day <= 7 and col < len(weeks) - 2:
            body.append(f'<text x="{x}" y="{y0 - 9}" class="mono" font-size="10.5" fill="{MUTED}">{MONTHS[first.month - 1]}</text>')
            last_month = first.month
        rects = []
        for day in week["contributionDays"]:
            row = (date.fromisoformat(day["date"]).weekday() + 1) % 7
            color = LEVELS.get(day["contributionLevel"], SURFACE_2)
            stroke = f' stroke="{LINE}"' if day["contributionLevel"] == "NONE" else ""
            title = f'{day["contributionCount"]} contribution(s) le {date.fromisoformat(day["date"]).strftime("%d/%m/%Y")}'
            rects.append(f'<rect x="{x}" y="{y0 + row * (cell + gap)}" width="{cell}" height="{cell}" rx="2.5" '
                         f'fill="{color}"{stroke}><title>{title}</title></rect>')
        body.append(f'<g class="week" style="animation-delay:{0.3 + col * 0.018:.3f}s">{"".join(rects)}</g>')

    legend_y = y0 + 7 * (cell + gap) + 14
    lx = x0 + len(weeks) * (cell + gap) - 5 * (cell + gap) - 4
    body.append(f'<text x="{lx - 44}" y="{legend_y + 9}" class="mono" font-size="10.5" fill="{MUTED}">moins</text>')
    for k, level in enumerate(LEVELS.values()):
        stroke = f' stroke="{LINE}"' if k == 0 else ""
        body.append(f'<rect x="{lx + k * (cell + gap)}" y="{legend_y}" width="{cell}" height="{cell}" rx="2.5" fill="{level}"{stroke}/>')
    body.append(f'<text x="{lx + 5 * (cell + gap) + 4}" y="{legend_y + 9}" class="mono" font-size="10.5" fill="{MUTED}">plus</text>')

    stats_y = legend_y + 46
    stats = (span(f"{calendar['totalContributions']}", SOFT_PINK, 700) + span(" contributions", FG)
             + span("  ·  ", MUTED) + span(str(active), SOFT_VIOLET, 700) + span(" jours actifs", FG)
             + span("  ·  ", MUTED) + span("série record ", FG) + span(f"{best} j", SOFT_BLUE, 700)
             + span("  ·  ", MUTED) + span("série en cours ", FG) + span(f"{current} j", SOFT_BLUE, 700))
    langs = span("dépôts publics : ", MUTED) + span("  ·  ", MUTED).join(
        span(name, STRING) + span(f" {count}", FG) for name, count in top)
    body.append(f'<text x="28" y="{stats_y}" class="mono stats" font-size="14" xml:space="preserve">{stats}</text>')
    body.append(f'<text x="28" y="{stats_y + 26}" class="mono stats" font-size="14" xml:space="preserve">{langs}</text>')
    updated = date.fromisoformat(days[-1]["date"]).strftime("%d/%m/%Y")
    body.append(f'<text x="28" y="{stats_y + 54}" class="mono stats" font-size="12" fill="{MUTED}"># mis à jour le {updated}, contributions publiques des 12 derniers mois</text>')
    height = stats_y + 54 + 26
    style = """
  .week { animation: pop .4s ease-out both; }
  .stats { animation: pop .5s ease-out 1.4s both; }
  @keyframes pop { from { opacity: 0; } to { opacity: 1; } }
  @media (prefers-reduced-motion: reduce) { .week, .stats { animation: none !important; } }"""
    return window(860, height, "~/sheddy — git log --stats", "\n".join(body), style)


def button(label, primary=False):
    width = int(len(label) * 8.6 + 40)
    if primary:
        fill = 'fill="url(#btn)"'
        defs = f'<linearGradient id="btn" x1="0" x2="1"><stop offset="0" stop-color="{PINK}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
        text_color, stroke = "#ffffff", ""
    else:
        fill, defs, text_color, stroke = f'fill="{BG}"', "", FG, f' stroke="{LINE}"'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="40" viewBox="0 0 {width} 40" role="img" aria-label="{escape(label)}">
<defs>{defs}</defs>
<rect x=".5" y=".5" width="{width - 1}" height="39" rx="5" {fill}{stroke}/>
<text x="{width / 2}" y="25" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="600" fill="{text_color}">{escape(label)}</text>
</svg>
"""


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "terminal.svg").write_text(terminal(), encoding="utf-8")
    for old in OUT.glob("project-*.svg"):  # anciennes cartes de projets
        old.unlink()
    token = github_token()
    if token:
        (OUT / "contributions.svg").write_text(contributions(fetch_activity(token)), encoding="utf-8")
    else:
        print("Pas de jeton GitHub : calendrier de contributions non mis à jour")
    for slug, label, primary in [("portfolio", "./portfolio ↗", True), ("linkedin", "./linkedin ↗", False),
                                 ("email", "./email ↗", False), ("cv", "./cv.pdf ↗", False)]:
        (OUT / f"btn-{slug}.svg").write_text(button(label, primary), encoding="utf-8")
    print("SVG générés dans", OUT)


if __name__ == "__main__":
    main()
