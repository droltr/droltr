#!/usr/bin/env python3
"""Rewrite the project section of README.md from the owner's public repositories.

Only public, non-archived repositories pushed in the last MONTHS months are listed.
A fork is listed only when it has its own pushes after it was forked.
The profile repository itself is never listed.

Usage: update_projects.py [--fixture repos.json]
Environment: GITHUB_REPOSITORY_OWNER (default droltr), GITHUB_TOKEN (optional, raises rate limits).
"""
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.request

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "droltr")
README = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "README.md")
MONTHS = 12          # how recent a repository must be to appear
FEATURED = 6         # repositories shown as cards; the rest go in a compact list
START, END = "<!-- PROJECTS:START -->", "<!-- PROJECTS:END -->"
# Public repositories that should never be listed (names, case-insensitive)
EXCLUDE = {"fail2ban", "proxmoxve"}


def api(path):
    req = urllib.request.Request(f"https://api.github.com/{path}")
    req.add_header("Accept", "application/vnd.github+json")
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch_repos():
    repos, page = [], 1
    while True:
        batch = api(f"users/{OWNER}/repos?type=owner&per_page=100&page={page}")
        repos += batch
        if len(batch) < 100:
            return repos
        page += 1


def parse(ts):
    return dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))


def select(repos, now):
    cutoff = now - dt.timedelta(days=MONTHS * 30)
    keep = []
    for r in repos:
        if r.get("private") or r.get("archived") or r.get("disabled"):
            continue
        if r["name"].lower() == OWNER.lower() or r["name"].lower() in EXCLUDE:
            continue
        pushed = parse(r["pushed_at"])
        if pushed < cutoff:
            continue
        if r.get("fork") and pushed - parse(r["created_at"]) < dt.timedelta(days=1):
            continue  # untouched fork
        keep.append(r)
    keep.sort(key=lambda r: r["pushed_at"], reverse=True)
    return keep


def text(s):
    """Escape repository text for use inside HTML in a README."""
    return html.escape((s or "").strip(), quote=True)


def meta(r, parents):
    bits = []
    if r.get("language"):
        bits.append(text(r["language"]))
    if r["name"] in parents:
        bits.append(f'fork of <a href="https://github.com/{text(parents[r["name"]])}">{text(parents[r["name"]])}</a>')
    if r.get("stargazers_count"):
        bits.append(f'★ {r["stargazers_count"]}')
    bits.append("updated " + parse(r["pushed_at"]).strftime("%b %Y"))
    return " · ".join(bits)


def card(r, parents):
    desc = text(r.get("description")) or "<i>No description yet</i>"
    return (
        f'<td width="50%" valign="top">\n\n'
        f'<a href="{text(r["html_url"])}"><b>{text(r["name"])}</b></a><br>\n'
        f'{desc}<br>\n'
        f'<sub>{meta(r, parents)}</sub>\n\n'
        f'</td>'
    )


def render(repos, parents):
    if not repos:
        return "<sub>No public projects updated recently.</sub>"
    featured, rest = repos[:FEATURED], repos[FEATURED:]
    rows = []
    for i in range(0, len(featured), 2):
        cells = [card(r, parents) for r in featured[i:i + 2]]
        if len(cells) == 1:
            cells.append('<td width="50%"></td>')
        rows.append("<tr>\n" + "\n".join(cells) + "\n</tr>")
    out = ["<table>", *rows, "</table>"]
    if rest:
        out += ["", "<details>", f"<summary>More public projects ({len(rest)})</summary>", "", "<br>", ""]
        for r in rest:
            desc = text(r.get("description"))
            out.append(f'- <a href="{text(r["html_url"])}"><b>{text(r["name"])}</b></a>'
                       + (f" · {desc}" if desc else "") + f" <sub>{meta(r, parents)}</sub>")
        out += ["", "</details>"]
    return "\n".join(out)


def main():
    if "--fixture" in sys.argv:
        with open(sys.argv[sys.argv.index("--fixture") + 1]) as f:
            data = json.load(f)
        repos, parents = data["repos"], data.get("parents", {})
    else:
        repos, parents = fetch_repos(), None
    now = dt.datetime.now(dt.timezone.utc)
    chosen = select(repos, now)
    if parents is None:
        parents = {}
        for r in chosen:
            if r.get("fork"):
                full = api(f"repos/{r['full_name']}")
                if full.get("parent"):
                    parents[r["name"]] = full["parent"]["full_name"]
    with open(README, encoding="utf-8") as f:
        readme = f.read()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(readme):
        sys.exit(f"README.md has no {START} … {END} block")
    new = pattern.sub(lambda _: f"{START}\n{render(chosen, parents)}\n{END}", readme)
    if new != readme:
        with open(README, "w", encoding="utf-8") as f:
            f.write(new)
        print(f"README.md updated: {len(chosen)} projects")
    else:
        print("README.md already up to date")


if __name__ == "__main__":
    main()
