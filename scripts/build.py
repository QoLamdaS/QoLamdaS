"""Draws every panel in assets/. Edit CONFIG, nothing else is required."""
import base64, datetime as dt, json, os, sys, urllib.request
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

CONFIG = {
    "name": "Your Name",
    "tagline": "Hobbyist coder. I build small things for fun.",
    "timezone": "Asia/Jakarta",
    "pet_name": "Miya",
    "stack": ["Python", "JavaScript", "HTML", "CSS", "Git"],
    # (file name, title, one-line description)
    "projects": [("project-1", "Project One", "What it does, in one line."),
                 ("project-2", "Project Two", "What it does, in one line.")],
}

ROOT = Path(__file__).resolve().parent.parent
BG, PANEL, EDGE, GREEN, MINT, GOLD = "#06170f", "#0c2a1c", "#1f6b45", "#2fd67b", "#d6ffe7", "#f2d46b"

def text(x, y, s, size=16, fill=MINT, anchor="start", weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="Trebuchet MS,Segoe UI,sans-serif">{escape(str(s))}</text>')

def panel(name, w, h, body):
    (ROOT / "assets" / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="{BG}" stroke="{EDGE}" stroke-width="2"/>'
        f'{body}</svg>', encoding="utf-8")

def fetch():
    if "--demo" in sys.argv:
        today = dt.datetime.now(ZoneInfo(CONFIG["timezone"])).date()
        days = {today - dt.timedelta(i): (i % 9 != 8) * 2 for i in range(60)}
        return days, 3, 5
    q = """query($u:String!){user(login:$u){followers{totalCount}
      repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
      contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": os.environ["GITHUB_REPOSITORY_OWNER"]}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"})
    u = json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
    days = {dt.date.fromisoformat(d["date"]): d["contributionCount"]
            for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]}
    return days, u["followers"]["totalCount"], u["repositories"]["totalCount"]

def streak_of(days, today):
    day = today if days.get(today) else today - dt.timedelta(1)  # an unfinished day doesn't break it
    n = 0
    while days.get(day):
        n, day = n + 1, day - dt.timedelta(1)
    return n

def pet(days):
    today = dt.datetime.now(ZoneInfo(CONFIG["timezone"])).date()
    locked, streak = bool(days.get(today)), streak_of(days, today)
    gif = ROOT / "pet" / ("lockin.gif" if locked else "eating.gif")
    if gif.exists():
        data = base64.b64encode(gif.read_bytes()).decode()
        art = f'<image x="30" y="30" width="220" height="220" href="data:image/gif;base64,{data}"/>'
    else:
        art = f'<circle cx="140" cy="140" r="80" fill="{PANEL}" stroke="{GREEN}" stroke-width="3"/>' + text(140, 146, f"add pet/{gif.name}", 16, MINT, "middle")
    accent = GOLD if locked else GREEN
    title = "Lock-in mode" if locked else "Nyawit time"
    line = f"{CONFIG['pet_name']} is focused. Today's commit is in." if locked else f"{CONFIG['pet_name']} is eating Green Buffs until you commit."
    squares = ""
    for i in range(14):
        d = today - dt.timedelta(13 - i)
        squares += f'<rect x="{300+i*36}" y="200" width="28" height="28" rx="6" fill="{accent if days.get(d) else PANEL}" stroke="{EDGE}"/>'
    panel("pet-streak", 840, 280,
        f'<style>.b{{animation:b {1 if locked else 2}s ease-in-out infinite}}@keyframes b{{50%{{transform:translateY(-8px)}}}}'
        '@media(prefers-reduced-motion:reduce){.b{animation:none}}</style>'
        f'<g class="b">{art}</g>' + text(300, 70, title, 34, accent, weight=700) + text(300, 102, line)
        + text(300, 170, f"{streak}-day streak", 44, MINT, weight=700) + text(300, 254, "Last 14 days", 13, GREEN))

def main():
    (ROOT / "assets").mkdir(exist_ok=True)
    days, followers, repos = fetch()
    c = CONFIG
    panel("header", 840, 190, text(420, 90, c["name"], 48, MINT, "middle", 700) + text(420, 130, c["tagline"], 18, GREEN, "middle")
          + f'<path d="M270 156H570" stroke="{GOLD}" stroke-width="3" stroke-linecap="round"/>')
    pet(days)
    for i, (n, label) in enumerate([("stats", None)]):
        items = [(sum(days.values()), "contributions, past year"), (repos, "public repos"), (followers, "followers")]
        panel(n, 840, 120, "".join(text(140+280*k, 62, v, 36, GREEN, "middle", 700) + text(140+280*k, 90, l, 14, MINT, "middle") for k, (v, l) in enumerate(items)))
    for slug, title, desc in c["projects"]:
        panel(slug, 410, 120, text(22, 48, title, 22, GREEN, weight=700) + text(22, 84, desc, 14))
    w = 800 / len(c["stack"])
    panel("stack", 840, 80, "".join(f'<rect x="{26+i*w}" y="20" width="{w-12}" height="40" rx="20" fill="{PANEL}" stroke="{EDGE}"/>'
          + text(20+i*w+w/2, 46, s, 15, MINT, "middle") for i, s in enumerate(c["stack"])))
    for slug, label in [("link-email", "Email"), ("link-social", "Social")]:
        panel(slug, 150, 44, text(75, 28, label, 16, GREEN, "middle", 700))
    panel("footer", 840, 70, text(420, 42, "Thanks for visiting. GG.", 16, GREEN, "middle"))

main()
