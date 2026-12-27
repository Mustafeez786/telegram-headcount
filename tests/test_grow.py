"""python3 -m unittest discover tests      HEADCOUNT_LIVE=1 also reads the real t.me"""
import os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_headcount import NOW, h, page, post
import grow as g

ABOUT = '<div class="tgme_channel_info_description">Chess for beginners</div>'
TOPICS = ("Why castling early saves beginners", "Three endgames everybody should know", "Knight forks explained with pictures", "Openings that need no memory",
          "Clock habits from tournament players", "Reading your own losses calmly", "Pawn chains and where they break", "Free puzzles sorted by difficulty",
          "Bishops love long diagonals", "Famous blunders worth laughing about", "Rook lifts for club evenings", "Coach answers letters today")


def channel(texts, about=ABOUT, subs="50"):
    html = page([post(i + 1, "40", 1000 - 24 * i, text=t) for i, t in enumerate(texts)], subs) + about
    return g.visit("demo", 40, get=lambda url: html if "before" not in url else page([], subs))


def text(found):
    return " | ".join(k + " " + t for k, t in found)


class Grow(unittest.TestCase):
    def test_good_channel_is_ready(self):
        ch = channel(TOPICS)
        self.assertEqual(ch["about"], "Chess for beginners")
        self.assertIn("front door is ready", text(g.door(ch)))

    def test_same_offer_every_day(self):
        found = text(g.door(channel(["Fresh stock today, best price, write to @seller now %d" % i for i in range(12)])))
        self.assertIn("12 of the last 12 posts repeat", found)
        self.assertIn("send people to @seller", found)
        self.assertNotIn("ready", found)

    def test_cyrillic_repeats_are_seen(self):
        self.assertIn("repeat", text(g.door(channel(["Свежий сток карт, лучшая цена сегодня %d" % i for i in range(12)]))))

    def test_empty_door(self):
        found = text(g.door(channel(TOPICS[:3], about="")))
        self.assertIn("No description", found)
        self.assertIn("Only 3 posts", found)

    def test_search_words(self):
        self.assertIn("Not in the title or @name: chess", text(g.door(channel(TOPICS), ["demo", "chess"])))

    def test_partners_by_views_not_subscribers(self):
        m = lambda n, s, v: {"name": n, "subscribers": s, "typical_views": v}
        rows = g.partners(m("me", 500, 100), [m("dead", 90000, 5), m("twin", 300, 110), m("big", 900, 5000)])
        use = {r["name"]: r["use"] for r in rows}
        self.assertEqual(rows[0]["name"], "twin")
        self.assertIn("swap: about", use["twin"])
        self.assertIn("small", use["dead"])
        self.assertIn("comment", use["big"])

    def test_no_views_does_not_break(self):
        g.partners({"typical_views": None}, [{"name": "x", "subscribers": 1, "typical_views": None}])

    def test_repair_comes_first(self):
        self.assertIn("Repair", g.step(50000, [1]))
        self.assertIn("by hand", g.step(1, []))

    def test_log_compares(self):
        with tempfile.TemporaryDirectory() as d:
            f, m = Path(d) / "x.csv", {"name": "demo", "subscribers": 1, "typical_views": 4}
            self.assertIsNone(g.log(f, m, NOW))
            self.assertEqual(g.log(f, dict(m, subscribers=9), NOW)["subscribers"], "1")
            self.assertEqual(len(f.read_text(encoding="utf8").splitlines()), 3)

    @unittest.skipUnless(os.environ.get("HEADCOUNT_LIVE"), "set HEADCOUNT_LIVE=1 to read the real t.me")
    def test_live(self):
        ch = g.visit("telegram", 20)
        self.assertTrue(ch["about"])
        self.assertGreater(sum(bool(p["words"]) for p in ch["posts"]), 10)
        self.assertTrue(g.door(ch))


if __name__ == "__main__":
    unittest.main()
