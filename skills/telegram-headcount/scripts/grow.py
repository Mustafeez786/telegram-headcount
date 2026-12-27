#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# ///
"""grow: what keeps people from joining this channel, and who could send some?

Reads public pages only, like headcount.py. No login. It joins, invites and writes to nobody.

  python3 grow.py @mine --words "chess, openings"      is the front door ready? what is the next step?
  python3 grow.py @mine @one @two                      also: which of these are partners of my size?
  python3 grow.py @mine --log growth.csv               add today's count to a file, compare with the last one
"""
import argparse, csv, json, re, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import headcount as h

SAME = 0.5      # share of common words from which two posts count as the same post
SHOWN = 15      # a visitor scrolls about this many posts before joining
OWN = {"s", "share", "joinchat", "addlist", "addstickers", "addemoji", "proxy", "iv", "boost", "c"}


def visit(name, want=40, get=h.fetch):
    """The channel as headcount reads it, plus description, words and links of each post."""
    pages = []

    def keep(url):
        pages.append(get(url))
        return pages[-1]

    ch = h.read(name, want, get=keep)
    about = re.search(r'tgme_channel_info_description[^>]*>(.*?)</div>', pages[0], re.S)
    ch["about"] = h.strip(about.group(1)) if about else ""
    extra = {}
    for page in pages:
        for block in re.split(r'(?=<div class="tgme_widget_message_wrap)', page)[1:]:
            pid = re.search(r'data-post="[^"/]+/(\d+)"', block)
            text = re.search(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>', block, re.S)
            source = re.search(r'tgme_widget_message_forwarded_from_name"[^>]*href="https://t\.me/([A-Za-z]\w{3,31})', block)
            if pid:
                body = text.group(1) if text else ""
                names = {n.lower() for n in re.findall(r'(?:t\.me/|@)([A-Za-z]\w{3,31})', body)} | ({source.group(1).lower()} if source else set())
                extra[int(pid.group(1))] = {"words": set(re.findall(r"\w{3,}", h.strip(body).lower())), "names": names - OWN - {ch["name"].lower()}}
    for p in ch["posts"]:
        p.update(extra.get(p["id"], {"words": set(), "names": set()}))
    return ch


def repeats(posts):
    """How many posts say what another of these posts already said."""
    n = 0
    for i, p in enumerate(posts):
        n += any(len(p["words"] & q["words"]) >= SAME * len(p["words"] | q["words"]) for j, q in enumerate(posts) if j != i and p["words"] and q["words"])
    return n


def door(ch, words=()):
    """What a visitor meets before joining: (level, text) lines."""
    out, last = [], ch["posts"][-SHOWN:]
    add = lambda level, text: out.append((level, text))
    if not ch["about"]:
        add("FIX", "No description. Say in one line who it is for and what they get.")
    if words:
        found = [w for w in words if w.lower() in (ch["title"] or "").lower() or w.lower().replace(" ", "") in ch["name"].lower()]
        missing = [w for w in words if w not in found]
        if missing:
            add("LOOK", "Not in the title or @name: %s. Telegram search looks there." % ", ".join(missing))
        else:
            add("OK", "Search words are in the title or @name.")
    if len(ch["posts"]) < 10:
        add("FIX", "Only %d posts. Have about ten good ones before you bring anybody." % len(ch["posts"]))
    if len(last) >= 5:
        same = repeats(last)
        if same * 2 >= len(last):
            add("FIX", "%d of the last %d posts repeat each other. A visitor has seen it all after one." % (same, len(last)))
        names = Counter(n for p in last for n in p["names"])
        if names and names.most_common(1)[0][1] >= .7 * len(last):
            who, n = names.most_common(1)[0]
            add("FIX", "%d of the last %d posts send people to @%s. That reads like a shop window. Let most posts be useful without it." % (n, len(last), who))
    if not any(level == "FIX" for level, _ in out):
        add("OK", "The front door is ready.")
    return out


def partners(mine, others):
    """Others sorted by how close their real views are to mine. Views, not subscribers."""
    me = mine["typical_views"] or 0
    rows = []
    for m in others:
        v = m["typical_views"] or 0
        times = v / me if me else None
        use = "too small to compare" if times is None or me < 20 else "swap: about your size" if .5 <= times <= 2 else "read and comment there: much bigger" if times > 2 else "small for a swap"
        rows.append({"name": m["name"], "subscribers": m["subscribers"], "typical_views": v, "times": round(times, 1) if times is not None else None, "use": use})
    return sorted(rows, key=lambda r: abs((r["times"] or 0) - 1))


def step(subs, fixes):
    if fixes:
        return "Repair the front door first. Everybody you bring now leaves again."
    if subs < 100:
        return "First readers by hand: people who already know you and want this, your site, your other accounts, and useful comments under bigger channels."
    if subs < 1000:
        return "Swap one recommendation with a channel of your size, and count what it brings with its own invite link."
    return "Make more of the kind of post that gets passed on (headcount.py shows it), then test one small paid post in a channel with real views."


def log(path, m, now=None):
    """Append today's count. Returns the earlier row of this channel, if there is one."""
    path, now, old = Path(path), now or datetime.now(timezone.utc), None
    if path.exists():
        with path.open(newline="", encoding="utf8") as f:
            old = next((r for r in reversed(list(csv.DictReader(f))) if r["channel"] == m["name"]), None)
    new = not path.exists()
    with path.open("a", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "channel", "subscribers", "typical_views"])
        w.writerow([now.date().isoformat(), m["name"], m["subscribers"], m["typical_views"]])
    return old


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("channel", help="your channel")
    ap.add_argument("others", nargs="*", help="channels your readers may also read")
    ap.add_argument("--words", default="", help="what people would type into search, separated by commas")
    ap.add_argument("--log", help="CSV file to keep the counts in")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        ch = visit(a.channel)
    except h.Stop as e:
        sys.exit("grow: %s" % e)
    m = h.measure(ch)[0]
    found = door(ch, [w.strip() for w in a.words.split(",") if w.strip()])
    others = []
    for name in a.others:
        try:
            others.append(h.measure(h.read(name, 40))[0])
        except h.Stop as e:
            print("grow: %s" % e, file=sys.stderr)
    rows = partners(m, others)
    old = log(a.log, m) if a.log else None
    nxt = step(m["subscribers"], [1 for level, _ in found if level == "FIX"])
    if a.json:
        print(json.dumps({"name": m["name"], "subscribers": m["subscribers"], "typical_views": m["typical_views"],
                          "front_door": [{"level": k, "text": t} for k, t in found], "partners": rows, "last_count": old, "next_step": nxt}, indent=1, ensure_ascii=False))
        return
    print("%s (@%s)\n%s subscribers, a typical post is seen %s times\n" % (m["title"], m["name"], h.short(m["subscribers"]), h.short(m["typical_views"])))
    if old:
        print("  last count %s: %s subscribers, %s views\n" % (old["date"], old["subscribers"], old["typical_views"]))
    for level, text in found:
        print("  %-5s %s" % (level, text))
    for r in rows:
        print("  @%-24s %8s subscribers %8s views  %s" % (r["name"], h.short(r["subscribers"]), h.short(r["typical_views"]), r["use"]))
    print("\nNext: " + nxt)


if __name__ == "__main__":
    main()
