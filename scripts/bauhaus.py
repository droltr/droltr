#!/usr/bin/env python3
"""Bauhaus-style SVG artwork for the profile README.

Run directly to regenerate the static pieces (header, section titles, toolbox).
update_projects.py imports card() to draw one card per featured project.
Every piece comes in a light and a dark version.
"""
import os
from xml.sax.saxutils import escape

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
FONT = "Futura, 'Century Gothic', 'Avenir Next', 'Helvetica Neue', Arial, sans-serif"
RED, YELLOW, BLUE = "#d62718", "#f2b705", "#1d4e9e"
THEMES = {
    "light": {"bg": "#ffffff", "ink": "#111111", "muted": "#555555", "soft": "#ececec"},
    "dark": {"bg": "#0d1117", "ink": "#f5f3ee", "muted": "#a8a8a8", "soft": "#1c2230"},
}


def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(title, {chr(34): "&quot;"})}">\n'
            f'<title>{escape(title)}</title>\n{body}\n</svg>\n')


def shape(kind, x, y, s, fill):
    """A circle, square or triangle filling the s-by-s box at x, y."""
    if kind == "circle":
        return f'<circle cx="{x + s / 2}" cy="{y + s / 2}" r="{s / 2}" fill="{fill}"/>'
    if kind == "square":
        return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{fill}"/>'
    return f'<path d="M{x} {y + s}L{x + s / 2} {y}L{x + s} {y + s}Z" fill="{fill}"/>'


def header(t):
    c = THEMES[t]
    blend = ' style="mix-blend-mode:multiply"' if t == "light" else ' opacity="0.9"'
    body = f'''<rect width="1200" height="400" fill="{c["bg"]}"/>
<rect x="760" y="0" width="440" height="400" fill="{c["soft"]}"/>
<circle cx="900" cy="210" r="150" fill="{RED}"/>
<rect x="960" y="70" width="190" height="190" fill="{BLUE}"{blend}/>
<path d="M800 400L930 170L1060 400Z" fill="{YELLOW}"/>
<rect x="1110" y="0" width="22" height="400" fill="{c["ink"]}"/>
<rect x="760" y="300" width="440" height="14" fill="{c["ink"]}"/>
<circle cx="1060" cy="340" r="26" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="10"/>
<g font-family="{FONT}" fill="{c["ink"]}">
<text x="60" y="205" font-size="150" font-weight="800" letter-spacing="-4">droltr</text>
<rect x="64" y="236" width="300" height="18" fill="{RED}"/>
<rect x="364" y="236" width="120" height="18" fill="{BLUE}"/>
<rect x="484" y="236" width="60" height="18" fill="{YELLOW}"/>
<text x="64" y="300" font-size="28" font-weight="500">networking, virtualization and</text>
<text x="64" y="338" font-size="28" font-weight="500">systems administration</text>
</g>'''
    return svg(1200, 400, "droltr: networking, virtualization and systems administration", body)


SECTIONS = [
    ("about", "About", "circle", RED),
    ("toolbox", "Toolbox", "triangle", YELLOW),
    ("projects", "Recent projects", "square", BLUE),
    ("activity", "Activity", "circle", YELLOW),
    ("thanks", "Acknowledgments", "square", RED),
]


def section(t, label, kind, colour):
    c = THEMES[t]
    body = f'''<rect width="1200" height="96" fill="{c["bg"]}"/>
{shape(kind, 0, 14, 56, colour)}
<text x="84" y="62" font-family="{FONT}" font-size="44" font-weight="800" letter-spacing="-1" fill="{c["ink"]}">{escape(label)}</text>
<rect x="0" y="84" width="1200" height="8" fill="{c["ink"]}"/>'''
    return svg(1200, 96, label, body)


TOOLS = [("Proxmox VE", RED), ("Fortinet", RED), ("Linux", "ink"), ("Python", BLUE), ("TypeScript", BLUE),
         ("React", BLUE), ("Bash", "ink"), ("PowerShell", "ink"), ("Docker", BLUE), ("Git", RED),
         ("Claude Code", YELLOW)]


def toolbox(t):
    c = THEMES[t]
    x, y, out = 0, 8, [f'<rect width="1200" height="136" fill="{c["bg"]}"/>']
    for name, colour in TOOLS:
        w = int(len(name) * 14.5 + 44)
        if x + w > 1200:
            x, y = 0, y + 64
        fill = c["ink"] if colour == "ink" else colour
        text = c["bg"] if colour == "ink" else ("#111111" if colour == YELLOW else "#ffffff")
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="52" fill="{fill}"/>'
                   f'<text x="{x + w / 2}" y="{y + 34}" text-anchor="middle" font-family="{FONT}" '
                   f'font-size="24" font-weight="700" fill="{text}">{escape(name)}</text>')
        x += w + 12
    return svg(1200, 136, "Toolbox: " + ", ".join(n for n, _ in TOOLS), "\n".join(out))


def wrap(text, width, lines):
    words, out, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= width:
            cur = f"{cur} {w}" if cur else w
        else:
            out.append(cur)
            cur = w
            if len(out) == lines:
                break
    if len(out) < lines and cur:
        out.append(cur)
    if len(out) == lines and " ".join(out) != " ".join(words):
        out[-1] = out[-1][: width - 1].rstrip(" ,.;:") + "…"
    return out


CARD_STYLES = [("circle", RED), ("square", BLUE), ("triangle", YELLOW)]


def card(t, i, name, description, meta):
    """One 600x240 project card; i picks the colour and shape."""
    c = THEMES[t]
    kind, colour = CARD_STYLES[i % 3]
    mark = "#111111" if colour == YELLOW else "#ffffff"
    size = min(36, int(400 / (max(len(name), 1) * 0.6)))
    lines = wrap(description or "No description yet", 34, 3)
    meta = meta if len(meta) <= 40 else meta[:39].rstrip(" /") + "…"
    desc = "".join(f'<text x="168" y="{114 + k * 28}" font-size="21" fill="{c["ink"]}">{escape(l)}</text>'
                   for k, l in enumerate(lines))
    body = f'''<rect width="600" height="240" fill="{c["bg"]}"/>
<rect x="3" y="3" width="594" height="234" fill="none" stroke="{c["ink"]}" stroke-width="6"/>
<rect x="6" y="6" width="134" height="228" fill="{colour}"/>
{shape(kind, 33, 80, 80, mark)}
<g font-family="{FONT}">
<text x="168" y="66" font-size="{size}" font-weight="800" letter-spacing="-0.5" fill="{c["ink"]}">{escape(name)}</text>
{desc}
<text x="168" y="214" font-size="17" font-weight="600" fill="{c["muted"]}">{escape(meta)}</text>
</g>'''
    return svg(600, 240, f"{name}: {description or ''}".rstrip(": "), body)


def write(name, content):
    with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    for t in THEMES:
        write(f"header-{t}.svg", header(t))
        write(f"toolbox-{t}.svg", toolbox(t))
        for key, label, kind, colour in SECTIONS:
            write(f"section-{key}-{t}.svg", section(t, label, kind, colour))
    print("static Bauhaus assets written")
