"""Génère les images SVG du README de profil (terminal, cartes de projets, boutons).

Couleurs et style repris du portfolio (src/index.css) : fond #07050f, néon rose / violet / bleu.
Usage : python3 generate.py   (écrit dans assets/)
"""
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
        prompt("ls projects/"),
        span("kofia-trans/", SOFT_BLUE, 600) + span("   ", FG) + span("tapakila/", SOFT_BLUE, 600)
        + span("   ", FG) + span("patrimoine/", SOFT_BLUE, 600),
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


def project(slug, name, lines, tags):
    body = [f'<text x="26" y="80" class="sans" font-size="20" font-weight="700" fill="{FG}">{escape(name)}</text>']
    for i, text in enumerate(lines):
        body.append(f'<text x="26" y="{108 + i * 21}" class="sans" font-size="13.5" fill="{MUTED}">{escape(text)}</text>')
    x, y = 26, 108 + len(lines) * 21 + 14
    for tag in tags:
        w = len(tag) * 7.3 + 18
        body.append(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="24" rx="4" fill="{SURFACE_2}" stroke="{LINE}"/>'
                    f'<text x="{x + 9}" y="{y + 16}" class="mono" font-size="12" fill="{STRING}">{escape(tag)}</text>')
        x += w + 7
    height = y + 24 + 24
    return window(420, height, f"~/projects/{slug}", "\n".join(body))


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
    projects = {
        "kofia-trans": ("Kofia Trans",
                        ["Gestion d'une coopérative de transport :", "courses, chauffeurs, revenus, commission."],
                        ["Spring Boot 4", "JWT", "JDBC", "Flyway"]),
        "tapakila": ("Tapakila — billetterie",
                     ["Réservation de billets d'événements, règles", "métier testées, site public et dashboard."],
                     ["Spring Boot 4", "PostgreSQL", "Neon", "React Admin"]),
        "patrimoine": ("Patrimoine · Numer Madagascar",
                       ["Modélisation et projection de patrimoine,", "application desktop Swing."],
                       ["Java", "Swing", "ANTLR4", "JUnit 5", "JaCoCo 80 %"]),
    }
    for slug, (name, lines, tags) in projects.items():
        (OUT / f"project-{slug}.svg").write_text(project(slug, name, lines, tags), encoding="utf-8")
    for slug, label, primary in [("portfolio", "./portfolio ↗", True), ("linkedin", "./linkedin ↗", False),
                                 ("email", "./email ↗", False), ("cv", "./cv.pdf ↗", False)]:
        (OUT / f"btn-{slug}.svg").write_text(button(label, primary), encoding="utf-8")
    print("SVG générés dans", OUT)


if __name__ == "__main__":
    main()
