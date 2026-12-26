# Help with telegram-headcount

Every change gets an answer. Small ones are the best ones.

**Without code**
- Count your own channel and compare it with Telegram's own statistics. Tell us if we were wrong, that is the most useful thing of all.
- Check a line in [what-is-known.md](skills/telegram-headcount/references/what-is-known.md). A new line needs a link.
- Translate the findings: Russian, Hindi, Persian, Spanish, Portuguese and Arabic are wanted.

**With code**
- One thing per pull request, with a test. Only pillow and what comes with Python.
- Nothing that needs a login, joins channels, or stores what people wrote.
- No label "fake". We count, people judge.

Do not post pictures of other people's channels to shame them.

Run the tests: `pip install pillow && python3 -m unittest discover tests` (add `HEADCOUNT_LIVE=1` to read the real Telegram)
