"""python3 -m unittest discover tests      HEADCOUNT_LIVE=1 also reads the real t.me"""
import csv, io, json, os, re, sys, tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(next(ROOT.glob("skills/*/scripts"))))
import headcount as h

NOW = datetime(2026, 12, 27, tzinfo=timezone.utc)


def post(i, views, hours, kind="", extra="", text="Hello <b>world</b> &amp; all"):
    at = (NOW - timedelta(hours=hours)).isoformat()
    seen = '<span class="tgme_widget_message_views">%s</span>' % views if views is not None else ""
    return ('<div class="tgme_widget_message_wrap js-widget_message_wrap"><div class="tgme_widget_message" data-post="demo/%d">%s%s'
            '<div class="tgme_widget_message_text js-message_text" dir="auto">%s</div>%s'
            '<a class="tgme_widget_message_date" href="#"><time datetime="%s" class="time">00:00</time></a></div></div>') % (i, extra, kind, text, seen, at)


def page(posts, subs="10K"):
    return ('<div class="tgme_channel_info_header_title"><span dir="auto">Demo &amp; Co</span></div>'
            '<div class="tgme_channel_info_counter"><span class="counter_value">%s</span> <span class="counter_type">subscribers</span></div>' % subs) + "".join(posts)


def look(posts, subs="10K"):
    ch = h.read("demo", 100, get=lambda url: page(posts if "before" not in url else [], subs))
    m, f, used = h.measure(ch, NOW)
    return m, " | ".join(k + " " + t for k, t in f), used, f


class Headcount(unittest.TestCase):
    def test_russian_findings(self):
        ch = h.read("demo", 100, get=lambda url: page([post(1, "4", 122 * 24)], "10"))
        sentence = "Дней без новых публикаций — 122."
        with patch.object(h, "read", return_value=ch), patch.object(h, "card") as card, \
                patch.object(h, "datetime", wraps=datetime) as clock:
            clock.now.return_value = NOW
            for args in ([], ["--json"]):
                argv = ["headcount.py", "@demo", "--lang", "ru", *args]
                with patch.object(sys, "argv", argv), patch.object(sys, "stdout", io.StringIO()) as out:
                    with self.assertRaises(SystemExit) as result:
                        h.main()
                self.assertEqual(result.exception.code, 0)
                if args:
                    report = json.loads(out.getvalue())
                    self.assertEqual(report["findings"][-1], {"level": "LOOK", "text": sentence})
                    self.assertEqual(report["typical_views"], 4)
                else:
                    self.assertIn(sentence, out.getvalue())
                self.assertEqual(card.call_args.args[1][-1], ("LOOK", "No new post for 122 days."))

    @patch.object(sys, "stdout", new_callable=io.StringIO)
    def test_csv_comparison(self, out):
        small, large = "@tiny", "@a_channel_with_a_long_name"
        channels = [h.read(small, 100, get=lambda url: page([post(1, "4", 60)], "10")),
                    h.read(large, 100, get=lambda url: page([post(1, "1.2K", 60)]))]
        with patch.object(h, "read", side_effect=channels), patch.object(sys, "argv", ["headcount.py", small, large, "--csv"]):
            with self.assertRaises(SystemExit) as result:
                h.main()
        self.assertEqual(result.exception.code, 0)
        self.assertEqual(list(csv.reader(out.getvalue().splitlines())), [
            ["channel", "subscribers", "typical_views", "reach", "usual_reach", "posts_per_week"],
            [large, "10000", "1200", "12.0", "11.4", "0"],
            [small, "10", "4", "", "", "0"],
        ])

    def test_numbers(self):
        for text, n in (("3.45M", 3450000), ("8.89M", 8890000), ("12K", 12000), ("1", 1), ("9 618 481", 9618481), ("985", 985), ("", None)):
            self.assertEqual(h.number(text), n)

    def test_names(self):
        for text in ("@demo", "demo", "https://t.me/demo", "t.me/s/demo/12", "https://t.me/demo?x=1"):
            self.assertEqual(h.clean(text), "demo")
        for bad in ("https://t.me/+AbCdEf", "../etc/passwd", "a b", "x"):
            with self.assertRaises(h.Stop):
                h.clean(bad)

    def test_page_is_read(self):
        title, subs, posts = h.parse(page([post(7, "1.2K", 50, '<a class="tgme_widget_message_photo_wrap"></a>'),
                                           post(8, "900", 60, extra='<div class="tgme_widget_message_forwarded_from">x</div>')]))
        self.assertEqual((title, subs), ("Demo & Co", 10000))
        self.assertEqual([(p["id"], p["views"], p["kind"], p["forwarded"]) for p in posts], [(7, 1200, "photo", False), (8, 900, "text", True)])
        self.assertEqual(posts[0]["starts"], "Hello world & all")

    def test_normal_channel(self):
        m, t, _, _ = look([post(i, str(1000 + 37 * (i % 7)), 1000 - 24 * i) for i in range(1, 31)])
        self.assertAlmostEqual(m["reach"], 11.1, delta=0.5)
        self.assertIn("Normal for this size", t)
        self.assertNotIn("LOOK", t)
        self.assertEqual(h.crowd(m)[0], "GOOD CROWD")
        self.assertEqual(h.crowd({**m, "reach": 60})[0], "FULL HOUSE")

    def test_empty_seats(self):
        m, t, _, _ = look([post(i, str(100 + 9 * (i % 5)), 1000 - 24 * i) for i in range(1, 31)])
        self.assertIn("far below the usual", t)
        self.assertIn("cannot tell which", t)
        self.assertEqual(h.crowd(m)[0], "EMPTY SEATS")

    def test_same_views_everywhere_is_only_a_sign(self):
        _, t, _, _ = look([post(i, str(1000 + i % 3), 1000 - 24 * i) for i in range(1, 31)])
        self.assertIn("A sign, not a proof", t)

    def test_new_posts_do_not_pull_the_number_down(self):
        m, _, _, _ = look([post(i, "1000", 1000 - 24 * i) for i in range(1, 21)] + [post(30, "20", 1), post(31, "5", 0.2)])
        self.assertEqual(m["typical_views"], 1000)

    def test_best_post(self):
        m, t, _, _ = look([post(i, "1.1K" if i != 9 else "8.8K", 1000 - 24 * i) for i in range(1, 31)])
        self.assertEqual((m["stars"][0]["id"], m["stars"][0]["times"]), (9, 8.0))

    def test_tiny_channel_gets_no_verdict(self):
        m, t, used, f = look([post(i, "4", 1000 - 24 * i) for i in range(1, 21)], "1")
        self.assertIn("Too small", t)
        self.assertNotIn("of 100 subscribers", t)
        self.assertEqual(h.crowd(m)[0], "HEADCOUNT")
        self.picture(m, f, used)

    def test_silent_channel(self):
        self.assertIn("No new post for", look([post(i, "900", 3000 - 24 * i) for i in range(1, 21)])[1])

    def test_no_public_page(self):
        with self.assertRaises(h.Stop):
            h.read("demo", 100, get=lambda url: "<html><title>Telegram: Contact</title></html>")

    def test_pages_are_joined_without_doubles(self):
        def get(url):
            b = int((re.search(r"before=(\d+)", url) or [0, 61])[1])
            return page([post(i, "500", 5000 - i) for i in range(max(1, b - 20), b)])
        ch = h.read("demo", 50, get=get)
        self.assertEqual([p["id"] for p in ch["posts"]], list(range(11, 61)))

    def picture(self, m, f, used):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "x.png"
            h.card(m, f, used, out)
            self.assertGreater(out.stat().st_size, 8000)

    def test_picture_for_every_reach(self):
        for views in ("3", "40", "1100", "25K"):
            m, _, used, f = look([post(i, views, 1000 - 24 * i) for i in range(1, 31)])
            self.picture(m, f, used)

    @unittest.skipUnless(os.environ.get("HEADCOUNT_LIVE"), "set HEADCOUNT_LIVE=1 to read the real t.me")
    def test_live(self):
        ch = h.read("telegram", 40)
        self.assertGreater(ch["subscribers"], 1000000)
        self.assertEqual(len(ch["posts"]), 40)
        self.assertGreater(sum(p["views"] is not None for p in ch["posts"]), 35)
        m, f, used = h.measure(ch)
        self.assertGreater(m["reach"], 1)


if __name__ == "__main__":
    unittest.main()
