"""Draw real GitHub statistics into assets/statistics and list public repositories in README.md.
Needs GITHUB_TOKEN (provided automatically in GitHub Actions). Standard library only."""
import json
import os
import re
import sys
import urllib.request
from collections import Counter
from datetime import date
from html import escape

from common import BLUE, CYAN, MUTED, PINK, PURPLE, ROOT, TEXT, glass, save, svg, text

PAL = [PURPLE, CYAN, BLUE, PINK, "#818cf8", "#2dd4bf"]
QUERY = """query($u:String!){user(login:$u){followers{totalCount}
 repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){totalCount
  nodes{name url description stargazerCount forkCount isArchived primaryLanguage{name} languages(first:10){edges{size node{name}}}}}
 contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(user, token):
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": QUERY, "variables": {"u": user}}).encode(),
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors") or not data.get("data", {}).get("user"):
        sys.exit(f"GitHub API error: {data.get('errors') or 'user not found'}")
    return data["data"]["user"]


def card(name, w, h, title, body):
    head = f'<rect width="{w}" height="{h}" rx="18" fill="url(#bg)"/>' + glass(6, 6, w - 12, h - 12) + text(30, 46, title, 24, TEXT, 800)
    stamp = text(w - 28, 44, f"updated {date.today().isoformat()}", 13, MUTED, anchor="end")
    save(f"statistics/{name}.svg", svg(w, h, head + stamp + body, title))


def streaks(days):
    longest = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    # a day that is still in progress does not break the current streak
    tail = days[:-1] if days and not days[-1][1] else days
    current = 0
    for _, n in reversed(tail):
        if not n:
            break
        current += 1
    return current, longest


def numbers(items, w=600):
    step = (w - 40) / len(items)
    return "".join(text(20 + step * (i + .5), 125, v, 40, CYAN, 800, "middle") + text(20 + step * (i + .5), 160, k, 15, MUTED, anchor="middle")
                   for i, (v, k) in enumerate(items))


def render(u, user):
    repos = u["repositories"]["nodes"]
    cc = u["contributionsCollection"]
    weeks = cc["contributionCalendar"]["weeks"]
    days = [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]

    card("overview", 600, 220, "Repository overview", numbers([(u["repositories"]["totalCount"], "public repos"), (sum(r["stargazerCount"] for r in repos), "stars"),
                                                              (sum(r["forkCount"] for r in repos), "forks"), (u["followers"]["totalCount"], "followers")]))
    size = Counter()
    for r in repos:
        for e in r["languages"]["edges"]:
            size[e["node"]["name"]] += e["size"]
    total = sum(size.values())
    body, x = "", 30.0
    for i, (lang, n) in enumerate(size.most_common(6)):
        width = 540 * n / total
        body += f'<rect x="{x:.1f}" y="66" width="{width:.1f}" height="16" fill="{PAL[i]}"/>'
        x += width
        cx, cy = 40 + (i % 2) * 280, 120 + (i // 2) * 32
        body += f'<circle cx="{cx}" cy="{cy - 5}" r="6" fill="{PAL[i]}"/>' + text(cx + 16, cy, f"{lang}  {100 * n / total:.1f}%", 17)
    card("languages", 600, 220, "Most-used languages", body or text(300, 120, "No language data yet", 18, MUTED, anchor="middle"))

    peak = max([n for _, n in days] + [1])
    body = ""
    for i, w in enumerate(weeks):
        for d in w["contributionDays"]:
            n = d["contributionCount"]
            row = date.fromisoformat(d["date"]).isoweekday() % 7
            fill, op = (CYAN if n > peak * .6 else BLUE if n > peak * .25 else PURPLE, 1) if n else ("#ffffff", .08)
            body += f'<rect x="{30 + i * 21.5:.1f}" y="{68 + row * 19}" width="16" height="15" rx="4" fill="{fill}" opacity="{op}"><title>{d["date"]}: {n}</title></rect>'
    card("calendar", 1200, 220, f'{cc["contributionCalendar"]["totalContributions"]} contributions in the last year', body)

    current, longest = streaks(days)
    card("streak", 600, 220, "Streak (last 12 months)", numbers([(current, "current, days"), (longest, "longest, days"), (sum(1 for _, n in days if n), "active days")]))

    months = Counter()
    for d, n in days:
        months[d[:7]] += n
    last = sorted(months)[-12:]
    top = max([months[m] for m in last] + [1])
    body = ""
    for i, m in enumerate(last):
        h = 100 * months[m] / top
        body += f'<rect x="{32 + i * 45}" y="{182 - h:.1f}" width="30" height="{h:.1f}" rx="4" fill="{PAL[i % 3]}"/>'
        body += text(47 + i * 45, 201, date.fromisoformat(m + "-01").strftime("%b"), 13, MUTED, anchor="middle")
    card("activity", 600, 220, "Monthly activity", body)

    lines = []
    for r in [r for r in repos if r["name"].lower() != user.lower() and not r["isArchived"]][:8]:
        desc = escape(" ".join((r["description"] or "No description yet").split()))
        desc = re.sub(r"([\\`*_\[\]|!])", r"\\\1", desc)
        lang = f' · `{r["primaryLanguage"]["name"]}`' if r["primaryLanguage"] else ""
        lines.append(f'- **<a href="{escape(r["url"])}">{escape(r["name"])}</a>**{lang}: {desc}')
    readme = ROOT / "README.md"
    block = "<!-- REPOS:START -->\n" + ("\n".join(lines) or "_No other public repositories yet._") + "\n<!-- REPOS:END -->"
    new = re.sub(r"<!-- REPOS:START -->.*?<!-- REPOS:END -->", lambda _: block, readme.read_text(encoding="utf-8"), flags=re.S)
    readme.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN to run this script.")
    user = os.environ.get("GITHUB_USER", "rohit-profile")
    render(fetch(user, token), user)
    import generate_assets
    generate_assets.manifest()
    print("statistics updated")
