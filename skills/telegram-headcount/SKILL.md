---
name: telegram-headcount
description: Count how many people really see the posts of a Telegram channel, and grow a channel with real readers. Reads the public page of any channel without login or key, compares it with channels of the same size, finds the best posts, checks what keeps visitors from joining, and picks partner channels by real views. Use when somebody asks if a Telegram channel is real, wants to buy an ad in one, wants more subscribers or followers, runs a channel that does not grow, or wants a post for it.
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

**The owner: "how do I get more subscribers?"**
1. Run `python3 scripts/grow.py @mine --words "what,people,search" --log growth.csv`. Add channels their readers may also read: `grow.py @mine @one @two`.
2. A line says FIX: do that first, together. Write the description or three different posts now. Bringing people to a door that is not ready wastes them.
3. Then take the method for their size from `references/growing.md`. One, not all. Say what it takes in hours and what was reported, and that it is no promise.
4. Every source gets its own invite link. Run the same command after two weeks: it shows the last count.

Ask where the readers live. For Russia the law changes what is allowed, see `references/growing.md`.
Refuse kindly: member adders, bought subscribers, mass messages, comment bots. Say why: the owner's own account pays for it. "From one to a million" is no plan: name the next step on the ladder (20, 100, 1,000).
Never post, join, invite or write to anybody for them without their yes to that text.

**A post is wanted**
Look at the channel first, then write in its own voice.
- The first line decides: it is all people see in the chat list and the notification. Say the news, not "Hello friends".
- One post, one thought. If somebody would pass it on, to whom? No answer, no post.
- Give three versions with different first lines. The owner posts it.

## Facts
`references/what-is-known.md` keeps apart what Telegram says, what somebody measured, and what is only repeated. Read it before stating a rule. `references/growing.md` has the ways to get readers, with sources, and what does harm.
