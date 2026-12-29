#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pillow>=10.1"]
# ///
"""telegram-headcount: how many people are really in a Telegram channel?

Reads the public page of a channel (t.me/s/name), the one every browser can open.
No login, no key, no bot. Works for any public channel, yours or not.

  python3 headcount.py @name                 findings, plus a picture to share
  python3 headcount.py @name --lang ru       Russian findings, English picture
  python3 headcount.py @name --posts 200     look further back (default 100)
  python3 headcount.py @one @two @three      side by side
  python3 headcount.py @first @second --csv  comparison as CSV
  python3 headcount.py @name --json          everything as JSON
"""
import argparse, csv, html, json, re, sys, time, urllib.error, urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

NAME = "telegram-headcount"
REPO = "github.com/Mustafeez786/" + NAME
SETTLED = 48  # hours until a post has collected most of its views
# Usual views per post as a share of subscribers, by size. TGMarket index of 24 October 2026, see references.
USUAL = [(1000, 10000, 21.6), (10000, 100000, 11.4), (100000, 1000000, 6.5), (1000000, 10 ** 12, 2.9)]


class Stop(Exception):
    pass


def number(text):
    m = re.search(r"([\d.,\s\u00a0]*\d)\s*([KMB]?)", text or "")
    if not m:
        return None
    raw = re.sub(r"[\s\u00a0,]", "", m.group(1))
    return int(round(float(raw) * {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[m.group(2)]))


def short(n):
    if n is None:
        return "-"
    for size, letter in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if n >= size:
            v = n / size
            return ("%.0f" if v >= 100 else "%.1f") % v + letter
    return "%d" % n


def clean(name):
    name = re.sub(r"^(https?://)?(t|telegram)\.me/(s/)?", "", name.strip()).lstrip("@").split("/")[0].split("?")[0]
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{3,31}", name):
        raise Stop("%r is not a public channel name. Private channels and invite links cannot be read." % name)
    return name


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (%s; +https://%s)" % (NAME, REPO), "Accept-Language": "en"})
    for wait in (2, 6, None):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf8", "replace")
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or wait is None:
                raise Stop("Telegram answered %d for %s" % (e.code, url))
        except (urllib.error.URLError, OSError) as e:
            if wait is None:
                raise Stop("cannot reach t.me (%s)" % getattr(e, "reason", e))
        time.sleep(wait)


def strip(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def parse(page):
    """(title, subscribers, posts) of one preview page. Posts are oldest first."""
    title = re.search(r'tgme_channel_info_header_title[^>]*>(.*?)</div>', page, re.S)
    subs = re.search(r'counter_value">([^<]*)</span>\s*<span class="counter_type">subscriber', page)
    posts = []
    for block in re.split(r'(?=<div class="tgme_widget_message_wrap)', page)[1:]:
        pid = re.search(r'data-post="[^"/]+/(\d+)"', block)
        when = re.search(r'<a class="tgme_widget_message_date"[^>]*>\s*<time[^>]*datetime="([^"]+)"', block)
        views = re.search(r'tgme_widget_message_views">([^<]*)<', block)
        if not pid or not when or "service_message" in block[:900]:
            continue
        text = re.search(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>', block, re.S)
        words = strip(text.group(1)) if text else ""
        kind = next((k for k, mark in (("poll", "tgme_widget_message_poll"), ("video", "tgme_widget_message_video"),
                                       ("photo", "tgme_widget_message_photo"), ("voice", "tgme_widget_message_voice"),
                                       ("file", "tgme_widget_message_document")) if mark in block), "text")
        posts.append({"id": int(pid.group(1)), "at": when.group(1), "views": number(views.group(1)) if views else None,
                      "kind": kind, "forwarded": "tgme_widget_message_forwarded_from" in block, "length": len(words),
                      "starts": words[:70],
                      "reactions": sum(number(strip(r)) or 0 for r in re.findall(r'<span class="tgme_reaction[^"]*">(.*?)</span>', block, re.S))})
    return strip(title.group(1)) if title else None, number(subs.group(1)) if subs else None, posts


def read(name, want, get=fetch):
    name, seen, before, title, subs = clean(name), {}, None, None, None
    while len(seen) < want:
        page = get("https://t.me/s/%s%s" % (name, "?before=%d" % before if before else ""))
        t, s, posts = parse(page)
        if before is None:
            title, subs = t, s
            if subs is None:
                raise Stop("@%s has no public page. It may be private, a group, a person, or it does not exist." % name)
        fresh = [p for p in posts if p["id"] not in seen]
        if not fresh:
            break
        seen.update((p["id"], p) for p in fresh)
        before = min(seen)
        if before <= 1:
            break
        time.sleep(0.7 if get is fetch else 0)
    return {"name": name, "title": title or name, "subscribers": subs, "posts": [seen[i] for i in sorted(seen)][-want:]}


def measure(ch, now=None):
    now = now or datetime.now(timezone.utc)
    posts = [dict(p, hours=(now - datetime.fromisoformat(p["at"])).total_seconds() / 3600) for p in ch["posts"] if p["views"] is not None]
    old = [p for p in posts if p["hours"] >= SETTLED and not p["forwarded"]]
    used = (old if len(old) >= 5 else posts)[-30:]
    m = {"name": ch["name"], "title": ch["title"], "subscribers": ch["subscribers"], "posts_read": len(ch["posts"]), "posts_used": len(used)}
    if not used:
        m.update(typical_views=None, reach=None)
        return m, [], used
    views = [p["views"] for p in used]
    mid = median(views)
    subs = ch["subscribers"] or 0
    m["typical_views"] = int(mid)
    m["reach"] = round(100 * mid / subs, 1) if subs else None
    m["usual_reach"] = next((u for a, b, u in USUAL if a <= subs < b), None)
    first, last = posts[0], posts[-1]
    days = max((first["hours"] - last["hours"]) / 24, 1)
    m["posts_per_week"] = round((len(posts) - 1) / days * 7, 1) if len(posts) > 1 else 0
    m["days_since_last_post"] = round(last["hours"] / 24, 1)
    ranked = sorted(views)
    q = lambda s: ranked[min(len(ranked) - 1, int(s * len(ranked)))]
    m["spread"] = round((q(.75) - q(.25)) / mid, 3) if mid else None
    everyone = [p for p in posts if p["hours"] >= SETTLED and not p["forwarded"]] or used
    base = median(p["views"] for p in everyone)
    m["stars"] = [{"id": p["id"], "times": round(p["views"] / base, 1), "views": p["views"], "kind": p["kind"], "length": p["length"], "starts": p["starts"]}
                  for p in sorted(everyone, key=lambda p: -p["views"])[:5] if base and p["views"] >= 1.5 * base]
    m["reactions_per_100_views"] = round(100 * sum(p["reactions"] for p in used) / max(sum(views), 1), 2) if any(p["reactions"] for p in posts) else None
    m["kinds"] = dict(Counter(p["kind"] for p in everyone).most_common())
    m["median_by_kind"] = {k: int(median(p["views"] for p in everyone if p["kind"] == k)) for k, n in m["kinds"].items() if n >= 5}
    m["forwarded_share"] = round(100 * sum(p["forwarded"] for p in posts) / len(posts))

    return m, findings(m), posts


MESSAGES = {
    "en": {
        "small": "Too small or too new for a verdict (subscribers: %d, posts counted: %d).",
        "seen": "%s of 100 subscribers see a typical post.",
        "low": "That is far below the usual %s for this size. Old audience, muted readers or bought subscribers: the page cannot tell which.",
        "below": "Below the usual %s for this size.",
        "outside": "More views than subscribers: posts are passed on, or found from outside.",
        "above": "Well above the usual %s for this size.",
        "normal": "Normal for this size (usual: %s).",
        "even": "Every post has almost the same number of views. Real readers are less even. A sign, not a proof.",
        "silent": "No new post for %d days.",
        "forwarded": "%d%% of the posts come from other channels.",
        "best": "Best post: %s times the usual (t.me/%s/%d).",
    },
    "ru": {
        "small": "Пока мало данных для оценки (подписчиков — %d, учтено публикаций — %d).",
        "seen": "Охват обычной публикации — %s из 100 подписчиков.",
        "low": "Это намного ниже обычного охвата для такого канала (%s%%). Причиной могут быть потеря интереса, отключённые уведомления или покупка подписчиков. По странице этого не определить.",
        "below": "Охват ниже обычного для каналов такого размера (%s%%).",
        "outside": "Просмотров больше, чем подписчиков. Публикации пересылают или находят за пределами канала.",
        "above": "Охват намного выше обычного для каналов такого размера (%s%%).",
        "normal": "Охват в пределах нормы для каналов такого размера (обычно %s%%).",
        "even": "У всех публикаций почти одинаковое число просмотров. Обычно разброс больше. Это лишь признак, а не доказательство.",
        "silent": "Дней без новых публикаций — %d.",
        "forwarded": "Доля публикаций из других каналов — %d%%.",
        "best": "Лучшая публикация по просмотрам (×%s) — t.me/%s/%d.",
    },
}


def findings(m, lang="en"):
    if not m["posts_used"]:
        return []
    text = MESSAGES[lang]

    def decimal(value):
        number = "%g" % value
        return number.replace(".", ",") if lang == "ru" else number

    f = []

    def add(level, key, *values):
        f.append((level, text[key] % values))

    subs = m["subscribers"] or 0
    if m["posts_used"] < 5 or subs < 100:
        add("LOOK", "small", subs, m["posts_used"])
    else:
        seen = "менее одного" if lang == "ru" and m["reach"] < 1 else people(m["reach"])
        add("SEEN", "seen", seen)
        u = m["usual_reach"]
        if u and m["reach"] < u / 4:
            add("LOOK", "low", decimal(u))
        elif u and m["reach"] < u / 1.7:
            add("LOOK", "below", decimal(u))
        elif u and m["reach"] > 100:
            add("OK", "outside")
        elif u and m["reach"] > u * 1.7:
            add("OK", "above", decimal(u))
        elif u:
            add("OK", "normal", decimal(u))
        if m["posts_used"] >= 15 and m["typical_views"] >= 200 and m["spread"] is not None and m["spread"] < 0.03:
            add("LOOK", "even")
    if m["days_since_last_post"] > 30:
        add("LOOK", "silent", m["days_since_last_post"])
    if m["forwarded_share"] >= 60:
        add("LOOK", "forwarded", m["forwarded_share"])
    if m["stars"]:
        s = m["stars"][0]
        add("OK", "best", decimal(s["times"]), m["name"], s["id"])
    return f


def crowd(m):
    """(name, one line) for the picture. It says how full the room is, never why."""
    u = m.get("usual_reach")
    if m["reach"] is None or m["posts_used"] < 5 or m["subscribers"] < 100 or not u:
        return "HEADCOUNT", "Too small or too new to tell."
    seen = "%s of 100 subscribers see a post, usual for this size: %g." % (people(m["reach"]), u)
    if m["reach"] < u / 4:
        return "EMPTY SEATS", seen
    if m["reach"] < u / 1.7:
        return "QUIET ROOM", seen
    if m["reach"] > u * 1.7:
        return "FULL HOUSE", seen
    return "GOOD CROWD", seen


def people(reach):
    if reach is None:
        return "-"
    if reach >= 100:
        return "100"
    return "%.0f" % reach if reach >= 1 else "Fewer than 1"


def header(d, m, X, font, ink):
    d.text((X, 54), crowd(m)[0], font=font(76), fill=ink)


def source(d, m, W, X, font, dim):
    d.text((X, 862), "VIEWS, POST BY POST", font=font(26), fill=dim)
    d.text((W - X, 865), "public page, middle of %d posts" % m["posts_used"], font=font(23), fill=dim, anchor="ra")


def footer(d, W, X, font, ink, lit):
    d.text((X, 1284), "How full is yours?", font=font(23), fill=ink)
    d.text((W - X, 1284), REPO, font=font(23), fill=lit, anchor="ra")


def card(m, f, posts, out):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default
    W, H, X = 1080, 1350, 64
    BG, INK, DIM, LIT, OFF, RED = (8, 18, 30), (228, 242, 250), (116, 148, 170), (84, 196, 255), (28, 48, 66), (255, 104, 88)
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    small = m["reach"] is None or m["posts_used"] < 5 or m["subscribers"] < 100
    header(d, m, X, font, INK)
    d.text((X, 146), "@" + m["name"], font=font(38), fill=LIT)
    d.text((W - X, 154), "%s subscribers" % short(m["subscribers"]), font=font(30), fill=DIM, anchor="ra")
    lit = 0 if small else min(100, max(0, int(round(m["reach"]))))
    step, r, top = 60, 21, 232
    for i in range(100):
        x, y = X + r + (i % 10) * step, top + r + (i // 10) * step
        on = i < lit
        d.ellipse((x - r, y - r, x + r, y + r), fill=LIT if on else None, outline=LIT if on else OFF, width=3)
    tx = X + 10 * step + 34
    big = "?" if small else "<1" if m["reach"] < 1 else people(m["reach"])
    d.text((tx, top - 6), big, font=font(170), fill=INK)
    for i, line in enumerate(("too small", "to tell") if small else ("of 100", "see a post")):
        d.text((tx, top + 206 + i * 46), line, font=font(38), fill=INK)
    if not small and m.get("usual_reach"):
        d.text((tx, top + 330), "usual for", font=font(27), fill=DIM)
        d.text((tx, top + 364), "this size: %g" % m["usual_reach"], font=font(27), fill=DIM)
    if not small and m["reach"] > 100:
        d.text((tx, top + 420), "and more from", font=font(27), fill=LIT)
        d.text((tx, top + 454), "outside", font=font(27), fill=LIT)
    y0, y1 = 916, 1050
    source(d, m, W, X, font, DIM)
    row = posts[-60:]
    if row:
        mid = median(p["views"] for p in row)
        ref = max(1, min(max(p["views"] for p in row), 3 * mid))
        w = (W - 2 * X) / len(row)
        for i, p in enumerate(row):
            h = max(3, min(1, p["views"] / ref) * (y1 - y0))
            d.rectangle((X + i * w, y1 - h, X + (i + 1) * w - max(2, w * .25), y1), fill=INK if p["views"] >= 1.5 * mid else LIT)
    y = 1088
    for kind, text in [t for t in f if t[0] != "SEEN"][:2]:
        for line in lines(text, font(27), W - 2 * X)[:2]:
            d.text((X, y), line, font=font(27), fill=RED if kind == "LOOK" else INK)
            y += 37
    d.line((X, 1262, W - X, 1262), fill=OFF, width=2)
    footer(d, W, X, font, INK, LIT)
    im.save(out)


def lines(text, face, wide):
    rows, row = [], ""
    for word in text.split():
        if row and face.getlength(row + " " + word) > wide:
            rows.append(row)
            row = word
        else:
            row = (row + " " + word).strip()
    return rows + [row]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("channel", nargs="+")
    ap.add_argument("--posts", type=int, default=100)
    ap.add_argument("--lang", choices=MESSAGES, default="en", help="language for text and JSON findings")
    output = ap.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true")
    output.add_argument("--csv", action="store_true")
    ap.add_argument("--out", default=".", help="folder for the picture")
    a = ap.parse_args()
    want, rows, failed = max(20, min(a.posts, 500)), [], False
    for name in a.channel:
        try:
            m, f, posts = measure(read(name, want))
        except Stop as e:
            print("%s: %s" % (NAME, e), file=sys.stderr)
            failed = True
            continue
        messages = f if a.lang == "en" else findings(m, a.lang)
        m["findings"] = [{"level": k, "text": t} for k, t in messages]
        m["crowd"], why = crowd(m)
        if len(a.channel) == 1 and posts and not a.csv:
            try:
                Path(a.out).mkdir(parents=True, exist_ok=True)
                pic = Path(a.out) / (m["name"] + ".headcount.png")
                card(m, f, posts, pic)
                m["picture"] = str(pic)
            except ImportError:
                print("no picture: pip install pillow", file=sys.stderr)
        rows.append(m)
    if a.json:
        print(json.dumps(rows[0] if len(a.channel) == 1 and rows else rows, indent=1, ensure_ascii=False))
    elif a.csv or len(a.channel) > 1:
        if a.csv:
            writer = csv.writer(sys.stdout, lineterminator="\n")
            writer.writerow(("channel", "subscribers", "typical_views", "reach", "usual_reach", "posts_per_week"))
        else:
            print("%-26s %11s %12s %12s %8s %11s" % ("channel", "subscribers", "typical view", "of 100 see", "usual", "posts/week"))
        for m in sorted(rows, key=lambda m: -(m["typical_views"] or 0)):
            reach = m["reach"] if m["subscribers"] >= 100 else None
            if a.csv:
                writer.writerow(("@" + m["name"], m["subscribers"], m["typical_views"], reach, m.get("usual_reach"), m.get("posts_per_week")))
            else:
                print("%-26s %11s %12s %12s %8s %11s" % ("@" + m["name"][:25], short(m["subscribers"]), short(m["typical_views"]),
                      "-" if reach is None else "%.1f" % reach, m.get("usual_reach") or "-", m.get("posts_per_week", "-")))
    elif rows:
        m = rows[0]
        print("%s (@%s)\n%s subscribers, a typical post is seen %s times\n" % (m["title"], m["name"], short(m["subscribers"]), short(m["typical_views"])))
        for x in m["findings"]:
            print("  %-5s %s" % (x["level"], x["text"]))
        if m.get("picture"):
            print("\n  picture to share: " + m["picture"])
            if m["crowd"] != "HEADCOUNT":
                print("  words to post with it: @%s: %s. %s How full is yours? %s" % (m["name"], m["crowd"], why, REPO))
        print("\nCounted from what Telegram shows everybody. Views are rounded by Telegram and include forwarded copies.")
    sys.exit(1 if failed and not rows else 0)


if __name__ == "__main__":
    main()
