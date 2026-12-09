#!/usr/bin/env python3
"""Refresh the generated parts of the profile.

Writes   assets/generated/stats-light.svg and stats-dark.svg
Updates  the table between <!-- RECENT:START --> and <!-- RECENT:END --> in README.md

Environment:
  GITHUB_TOKEN      token for the GitHub API (the Actions default token works)
  GH_USER           account name, default "maroofiums"
  PREPRINTS         number shown in the record column, default 3
  EXCLUDE_LANGS     comma list left out of the language bars, default "Jupyter Notebook"
  MAX_LANG_REPOS    cap on per-repo language calls (testing without a token)
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

from figlib import SANS, SERIF, THEMES, e, frame, lerp_hex, write

USER = os.environ.get("GH_USER", "maroofiums")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
PREPRINTS = int(os.environ.get("PREPRINTS", "3"))
EXCLUDE = {s.strip() for s in os.environ.get("EXCLUDE_LANGS", "Jupyter Notebook").split(",") if s.strip()}
MAX_LANG_REPOS = int(os.environ.get("MAX_LANG_REPOS", "1000"))
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "generated"
PROFILE_REPO = USER  # the special repo that holds this README; bot commits are not "work"


# ----------------------------------------------------------------------------
# Data collection
# ----------------------------------------------------------------------------
def request(url, data=None, accept="application/vnd.github+json"):
    headers = {"User-Agent": f"{USER}-profile-bot", "Accept": accept}
    if TOKEN and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {TOKEN}"
    body = None
    if data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def get_json(url):
    return json.loads(request(url))


def fetch_user():
    return get_json(f"https://api.github.com/users/{USER}")


def fetch_repos():
    repos, page = [], 1
    while True:
        chunk = get_json(
            f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&sort=pushed"
        )
        repos += chunk
        if len(chunk) < 100:
            return repos
        page += 1


def language_shares(repos):
    """Bytes per language when a token allows many calls, else repo counts."""
    own = [r for r in repos if not r["fork"] and r["name"] != PROFILE_REPO]
    totals = {}
    mode = "code volume"
    if TOKEN:
        for r in own[:MAX_LANG_REPOS]:
            try:
                langs = get_json(r["languages_url"])
            except (urllib.error.URLError, ValueError) as exc:
                print(f"warn: languages for {r['name']}: {exc}", file=sys.stderr)
                continue
            for k, v in langs.items():
                if k not in EXCLUDE:
                    totals[k] = totals.get(k, 0) + v
    if not totals:
        mode = "repository"
        for r in own:
            k = r.get("language")
            if k and k not in EXCLUDE:
                totals[k] = totals.get(k, 0) + 1
    total = sum(totals.values()) or 1
    ranked = sorted(totals.items(), key=lambda kv: -kv[1])[:6]
    return [(k, 100.0 * v / total) for k, v in ranked], mode


def year_ranges(created_year):
    now = dt.datetime.now(dt.timezone.utc)
    return [(y, f"{y}-01-01", f"{y}-12-31") for y in range(created_year, now.year + 1)]


def calendar_graphql(created_year):
    """GraphQL returns at most one year per query, so fetch each year and merge."""
    q = (
        "query($u:String!,$from:DateTime!,$to:DateTime!){user(login:$u){"
        "contributionsCollection(from:$from,to:$to){contributionCalendar{"
        "weeks{contributionDays{date contributionCount}}}}}}"
    )
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    days = {}
    for y, a, b in year_ranges(created_year):
        to = min(f"{b}T23:59:59Z", now)
        raw = request("https://api.github.com/graphql", {
            "query": q, "variables": {"u": USER, "from": f"{a}T00:00:00Z", "to": to}})
        cal = json.loads(raw)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        for w in cal["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
    return sorted(days.items())


def parse_calendar_html(h):
    cells = {}
    for tag in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", h):
        d = re.search(r'data-date="([^"]+)"', tag)
        i = re.search(r'\sid="([^"]+)"', tag)
        if d and i:
            cells[i.group(1)] = d.group(1)
    days = {}
    for ident, text in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*([^<]+?)\s*</tool-tip>', h):
        if ident in cells:
            m = re.match(r"(\d+)\s+contribution", text)
            days[cells[ident]] = int(m.group(1)) if m else 0
    return days


def calendar_scrape(created_year):
    """Public fallback: parse the contribution calendar HTML, one year per request."""
    days = {}
    for y, a, b in year_ranges(created_year):
        h = request(f"https://github.com/users/{USER}/contributions?from={a}&to={b}", accept="text/html")
        days.update(parse_calendar_html(h))
    return sorted(days.items())


def get_calendar(created_year):
    for name, fn in (("graphql", calendar_graphql), ("html", calendar_scrape)):
        try:
            cal = fn(created_year)
            if cal:
                print(f"calendar via {name}: {len(cal)} days")
                return cal
        except Exception as exc:  # network, auth, markup change
            print(f"warn: calendar via {name} failed: {exc}", file=sys.stderr)
    return []


def streaks(cal):
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    days = [(d, c) for d, c in cal if d <= today]
    longest = run = 0
    for _, c in days:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    current = 0
    for idx in range(len(days) - 1, -1, -1):
        d, c = days[idx]
        if c > 0:
            current += 1
        elif d == today and idx == len(days) - 1:
            continue  # today is not over yet
        else:
            break
    return current, longest, sum(c for _, c in days)


# ----------------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------------
def level(c):
    return 0 if c == 0 else 1 if c <= 3 else 2 if c <= 7 else 3 if c <= 12 else 4


def stats_figure(t, user, repos, langs, mode, cal):
    W, H = 830, 250
    created = dt.datetime.fromisoformat(user["created_at"].replace("Z", "+00:00")).year
    cur, longest, total = streaks(cal) if cal else (None, None, None)
    out = []

    def title(x, text, w):
        out.append(
            f'<text x="{x}" y="44" font-family="{SERIF}" font-style="italic" font-size="15" '
            f'fill="{t["muted"]}">{e(text)}</text>'
            f'<path d="M{x} 54H{x + w}" stroke="{t["rule"]}" stroke-width="1"/>'
        )

    # Column 1: record
    title(28, "Record", 200)
    rows = [
        (f'{user["public_repos"]:,}', "public repositories"),
        (str(PREPRINTS), "preprints on Zenodo"),
        (f"{total:,}" if total is not None else "n/a", "contributions, all time"),
        (str(created), "on GitHub since"),
    ]
    for i, (val, lab) in enumerate(rows):
        y = 88 + i * 44
        out.append(
            f'<text x="28" y="{y}" font-family="{SERIF}" font-size="24" '
            f'fill="{t["ink"]}">{e(val)}</text>'
            f'<text x="28" y="{y + 15}" font-family="{SANS}" font-size="12" '
            f'fill="{t["muted"]}">{e(lab)}</text>'
        )
    out.append(f'<path d="M258 28V222" stroke="{t["grid"]}" stroke-width="1"/>')

    # Column 2: languages
    title(288, f"Languages by {mode}", 262)
    top = max((p for _, p in langs), default=1) or 1
    for i, (name, pct) in enumerate(langs):
        y = 86 + i * 25
        bw = max(2.0, 120 * pct / top)
        out.append(
            f'<text x="288" y="{y}" font-family="{SANS}" font-size="13" '
            f'fill="{t["ink"]}">{e(name)}</text>'
            f'<rect x="386" y="{y - 9}" width="120" height="8" rx="2" fill="{t["grid"]}"/>'
            f'<rect x="386" y="{y - 9}" width="{bw:.1f}" height="8" rx="2" fill="{t["accent"]}">'
            f'<animate attributeName="width" from="0" to="{bw:.1f}" dur="1.1s" fill="freeze"/>'
            f"</rect>"
            f'<text x="516" y="{y}" font-family="{SANS}" font-size="12" '
            f'fill="{t["muted"]}">{pct:.0f}%</text>'
        )
    out.append(f'<path d="M568 28V222" stroke="{t["grid"]}" stroke-width="1"/>')

    # Column 3: streak and calendar
    title(598, "Streak", 204)
    if cal:
        for x, val, lab in ((598, cur, "days, current"), (706, longest, "days, longest")):
            out.append(
                f'<text x="{x}" y="92" font-family="{SERIF}" font-size="34" '
                f'fill="{t["hi"]}">{val}</text>'
                f'<text x="{x}" y="110" font-family="{SANS}" font-size="12" '
                f'fill="{t["muted"]}">{lab}</text>'
            )
        last = cal[-126:]  # 18 weeks
        first_dow = (dt.date.fromisoformat(last[0][0]).weekday() + 1) % 7  # Sunday = 0
        for i, (d, c) in enumerate(last):
            col, row = (i + first_dow) // 7, (i + first_dow) % 7
            fill = lerp_hex(t["grid"], t["hi"], level(c) / 4) if c else t["grid"]
            out.append(
                f'<rect x="{598 + col * 11}" y="{128 + row * 11}" width="9" height="9" '
                f'rx="1.5" fill="{fill}"/>'
            )
        out.append(
            f'<text x="598" y="236" font-family="{SERIF}" font-size="11" '
            f'fill="{t["muted"]}">Fig. 2  Last 18 weeks of activity.</text>'
        )
    else:
        out.append(
            f'<text x="598" y="92" font-family="{SANS}" font-size="13" fill="{t["muted"]}">'
            f"Contribution calendar unavailable.</text>"
        )
    return frame(W, H, "\n".join(out), t, f"GitHub record for {USER}",
                 "Repository counts, language shares and contribution streak.", grid=True)


# ----------------------------------------------------------------------------
# README block
# ----------------------------------------------------------------------------
def recent_table(repos):
    own = [r for r in repos if not r["fork"] and r["name"] != PROFILE_REPO]
    own.sort(key=lambda r: r["pushed_at"], reverse=True)
    lines = ["| Repository | Language | Last push |", "| --- | --- | --- |"]
    for r in own[:6]:
        pushed = dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00"))
        desc = (r.get("description") or "").strip()
        desc = (desc[:88] + "...") if len(desc) > 90 else desc
        cell = f"[**{r['name']}**]({r['html_url']})" + (f"<br>{desc}" if desc else "")
        lines.append(f"| {cell} | {r.get('language') or '-'} | {pushed:%d %b %Y} |")
    return "\n".join(lines)


def update_readme(block):
    path = ROOT / "README.md"
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    pat = re.compile(r"(<!-- RECENT:START -->)(.*?)(<!-- RECENT:END -->)", re.S)
    if not pat.search(text):
        print("warn: RECENT markers not found in README.md", file=sys.stderr)
        return
    path.write_text(pat.sub(lambda m: f"{m.group(1)}\n{block}\n{m.group(3)}", text), encoding="utf-8")


def main():
    user = fetch_user()
    repos = fetch_repos()
    langs, mode = language_shares(repos)
    created_year = int(user["created_at"][:4])
    cal = get_calendar(created_year)
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    cal = [(d, c) for d, c in cal if d <= today]  # drop days that have not happened yet
    for name, t in THEMES.items():
        write(OUT / f"stats-{name}.svg", stats_figure(t, user, repos, langs, mode, cal))
    update_readme(recent_table(repos))
    print("done:", len(repos), "repos,", len(langs), "languages")


if __name__ == "__main__":
    main()
