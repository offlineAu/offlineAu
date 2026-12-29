"""Draws the soft UI activity panels. Reads GitHub GraphQL contribution JSON on stdin:
gh api graphql -f query='{user(login:"offlineAu"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}' | python3 github-profile/activity.py
"""
import datetime, json, pathlib, sys

cal = json.load(sys.stdin)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
days = [d for w in cal["weeks"] for d in w["contributionDays"]]
weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
longest = run = 0
for d in days:
    run = run + 1 if d["contributionCount"] else 0
    longest = max(longest, run)
stats = [(f'{cal["totalContributions"]:,}', "contributions"), (str(sum(1 for d in days if d["contributionCount"])), "active days"), (f"{longest} days", "longest streak")]
end = datetime.date.fromisoformat(days[-1]["date"])
asof = f"12 months to {end:%b} {end.day}, {end.year}"
THEMES = {"light": ("#e6e1d8", "#c4bfb8", "#fffff8", "#24211e", "#5c564d", "#7a5a28"),
          "dark": ("#212121", "#191919", "#3c3c3c", "#efeae1", "#b0a99d", "#d2b274")}
for name, (base, dk, lt, ink, mut, acc) in THEMES.items():
    def raised(x, y, w, h, r):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{base}" filter="url(#r)"/>'
    body = ""
    for i, (value, label) in enumerate(stats):
        x = 200 + i * 400
        body += f'<text x="{x}" y="72" font-size="54" font-weight="700" fill="{ink}" text-anchor="middle">{value}</text><text x="{x}" y="110" font-size="22" fill="{mut}" text-anchor="middle">{label}</text>'
        if i:
            body += f'<rect x="{x-201}" y="34" width="3" height="80" rx="1.5" fill="{dk}"/><rect x="{x-198}" y="34" width="2" height="80" rx="1" fill="{lt}"/>'
    body += f'<text x="48" y="178" font-size="20" fill="{acc}" font-weight="700">Weekly contributions</text><text x="1152" y="178" font-size="20" fill="{mut}" text-anchor="end">{asof}</text>'
    body += f'<rect x="40" y="200" width="1120" height="214" rx="26" fill="{base}" stroke="{dk}" stroke-width="3"/><rect x="43" y="203" width="1117" height="211" rx="24" fill="none" stroke="{lt}" stroke-width="2"/>'
    step, top = 1048 / len(weeks), max(weeks) or 1
    for i, n in enumerate(weeks):
        h = 10 + 160 * n / top
        body += f'<rect class="b" x="{76+i*step:.1f}" y="{396-h:.1f}" width="{step*0.6:.1f}" height="{h:.1f}" rx="{step*0.3:.1f}" fill="{acc}" style="animation-delay:{i*0.02:.2f}s"/>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="GitHub contributions: {stats[0][0]} contributions, {stats[1][0]} active days, longest streak {stats[2][0]}, {asof}" viewBox="0 0 1200 450" width="1200" height="450" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">'
           f'<style>.b{{transform-box:fill-box;transform-origin:bottom;animation:g .8s ease-out backwards}}@keyframes g{{from{{transform:scaleY(0)}}}}@media (prefers-reduced-motion:reduce){{.b{{animation:none}}}}</style>'
           f'<defs><filter id="r" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="-10" dy="-10" stdDeviation="10" flood-color="{lt}" result="a"/>'
           f'<feDropShadow in="SourceGraphic" dx="10" dy="10" stdDeviation="10" flood-color="{dk}" result="b"/><feMerge><feMergeNode in="a"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
           f'<rect width="1200" height="450" fill="{base}"/>{body}</svg>\n')
    (pathlib.Path(__file__).parent / "soft" / f"activity-{name}.svg").write_text(svg)
