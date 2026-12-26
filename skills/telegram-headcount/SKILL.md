---
name: telegram-headcount
description: Count how many people really see the posts of a Telegram channel. Reads the public page of any channel without login or key, compares it with channels of the same size, finds the posts that did far better than usual, and draws one picture. Use when somebody asks if a Telegram channel is real, wants to buy an ad in one, runs a channel that does not grow, or wants a post for it.
license: MIT
---

# telegram-headcount

Only Telegram channels. Count first, then talk.

## Count
Run `uv run scripts/headcount.py @NAME --json` (or `python3`, with pillow for the picture). Several names give a table. It reads only the page every browser can open. Private channels, groups and people cannot be read.

Read `findings`, `reach` (views of a typical post per 100 subscribers), `usual_reach` (same size), `stars` (best posts), `median_by_kind`. Show the picture.

**Never call a channel fake, a scam or bought.** Low numbers have several causes: an old audience, muted readers, purged accounts, bought subscribers. The page cannot tell which. Say what was counted and what it can mean.

## Who is asking?

**A reader: "is this channel real?"**
Three lines: how many of 100 see a post, how that compares, what else stands out. Many real people see a scam too: a high count does not make an offer safe. If the channel asks for money, a key or a code, say that this is the real question.

**Somebody who wants to buy an ad**
Price divided by typical views, times 1000, is the price for a thousand views. Compare channels by that, never by subscribers. Ask the owner for a screenshot of Telegram's own statistics (views per post, notifications on). Suggest one small ad first, with its own link to count clicks.

**The owner: "why does it not grow?"**
1. Open the best three posts (`t.me/NAME/ID`) and the last three. Say in one sentence what the best ones share.
2. Name one thing to do this week, not ten:

| What the count shows | First step |
|---|---|
| few of 100 see a post | fewer, better posts for two weeks; people mute channels that talk too much |
| normal reach, no growth | posts that are worth passing on: forwarded copies carry the channel's name |
| one kind of post far ahead (`median_by_kind`) | three more of that kind |
| long silence | one post that says what comes now, then a rhythm you can keep |
| most posts forwarded from others | write one line of your own to each, or stop |
| under 100 subscribers | no numbers yet. Ask twenty people who really want it, one by one |

3. Count again after two weeks and compare with their own earlier count.

**A post is wanted**
Look at the channel first, then write in its own voice.
- The first line decides: it is all people see in the chat list and the notification. Say the news, not "Hello friends".
- One post, one thought. If somebody would pass it on, to whom? No answer, no post.
- Give three versions with different first lines. The owner posts it.

## Facts
`references/what-is-known.md` keeps apart what Telegram says, what somebody measured, and what is only repeated. Read it before stating a rule.
