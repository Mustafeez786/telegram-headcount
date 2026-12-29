# telegram-headcount

**How many people are really in that Telegram channel?**

The number at the top says who once pressed "Join". This counts who still reads.

<img src="docs/example.png" width="420" alt="Headcount of the channel @telegram: one hundred dots, the lit ones are the subscribers who see a typical post, with the usual number for a channel of this size and the views of each post">

That is Telegram's own channel, counted from its public page.

## How full is yours?

| It says | because |
|---|---|
| **FULL HOUSE** | far more people see a post than usual for that size |
| **GOOD CROWD** | normal for that size |
| **QUIET ROOM** | clearly fewer than usual |
| **EMPTY SEATS** | less than a quarter of the usual |

**[Show us your channel](https://github.com/Mustafeez786/telegram-headcount/issues/3)** and tell us if we counted right. It says how full the room is, never why.

## Count one

Paste this into Claude Code, Codex or Cursor:

```
npx skills add Mustafeez786/telegram-headcount
```

Then ask: **is @somechannel real?**

Without any AI:

```
uv run https://raw.githubusercontent.com/Mustafeez786/telegram-headcount/main/skills/telegram-headcount/scripts/headcount.py @somechannel
```

No login, no key, no bot, no phone number. It opens the page that every browser can open, `t.me/s/name`.

Add `--lang ru` for Russian findings in the terminal or in the `findings` field of `--json`.
The picture and labels stay in English. The default is `--lang en`.

## For whom

| You | You get |
|---|---|
| **read** a channel and wonder | how many of 100 subscribers see a post, and what is usual for that size |
| want to **buy an ad** | channels side by side, by people instead of by subscribers |
| **run** a channel | your best posts, what they share, and one thing to do this week |
| want it to **grow** | what keeps visitors from joining, partners of your real size, and the next step |
| need a **post** | three versions in the channel's own voice |

```
python3 headcount.py @one @two @three
python3 headcount.py @first @second --csv > comparison.csv
```

Use `--csv` to open the comparison in a spreadsheet. It keeps full channel names and writes counts as numbers. Missing values are blank.

## Grow one

Ask: **how do I get more subscribers for @mychannel?** Or without any AI, in the folder `scripts`:

```
python3 grow.py @mychannel @one @two --words "chess, openings" --log growth.csv
```

- **Front door:** no description, the same post again and again, every post a sales pitch. Repair this before you bring people.
- **Partners:** which of these channels has as many real readers as you. Subscribers do not count here.
- **Next step** for your size, and your last count beside today's.

We looked through the growth tools on GitHub. Those with the most stars push strangers into a chat, and Telegram limits accounts for that. What brings real readers, with sources: [How a channel really gets readers](skills/telegram-headcount/references/growing.md).

## What it does not do

- It does not turn one subscriber into a million. Nothing does.
- It does not say "fake". Few views can mean an old audience, muted readers or bought subscribers, and the public page cannot tell which. It says what it counted.
- A channel that many people read can still be a scam. Never send money, keys or codes because a number looks good.
- It cannot read private channels, groups or people, and it stores nothing.
- It does not post, join or invite.

## Every number has a source

[What is known about Telegram channels](skills/telegram-headcount/references/what-is-known.md): what Telegram says, what somebody measured, and what is only repeated a lot. If one has changed, [tell us](https://github.com/Mustafeez786/telegram-headcount/issues/new).

## Help

Good first jobs are in [CONTRIBUTING.md](CONTRIBUTING.md).

Not made or approved by Telegram. Made by Mustafeez Alam with Claude. MIT.
