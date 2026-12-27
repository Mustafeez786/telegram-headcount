# How a Telegram channel really gets readers

Checked on 27 December 2026. Nobody here has found a tool that turns one subscriber into a million, and we looked: GitHub, skill collections and growth blogs.

A channel post is shown to people who already follow. So new readers come from outside: another channel, search, a link, a forwarded post, or an ad. Every honest method below is one of these.

## The order that works
1. **Front door.** `grow.py @mine` until nothing says FIX.
2. **First hundred by hand.** People who already know you and want this.
3. **Then partners, folders, ads.** They multiply what is there. Zero times anything is zero.

## Methods
"Reported" means a blog or an agency wrote it. Most of them sell promotion. Take it as a rough size, not as a promise.

| Method | Works from | How | Reported | Trap |
|---|---|---|---|---|
| People you know | 0 | Ask one by one, only those who would want it. An owner can add [the first 200](https://telegram.org/faq_channels) | - | Adding people who did not agree gets you reported |
| Your own places | 0 | Link on your site, in your profiles, video descriptions, mail signature | - | Marketplaces often forbid links to outside contacts. Read the rules first |
| Useful comments | 0 | Under fresh posts of bigger channels, as yourself. Add a fact or your own experience. Your profile leads to the channel | [10 to 20 readers a round](https://habr.com/ru/post/948826) of 100 or more channels, 2 to 4 hours, by one author | Links and "great post" get you banned. Do not automate it |
| Search | 0 | The words people type belong in the title and @name | [13 to 15 of 100 new readers](https://blog.eprofit.me/kak-prodvigat-telegram-kanal-v-2026-rabochie-sposoby-rosta-auditorii/) | Results change without notice, see below |
| Posts worth passing on | any | One checklist, comparison or how-to a week that somebody would send to a friend | - | Multiplies readers you have. Does not find the first ones |
| Swap | about 100 | Two channels of one topic recommend each other. Choose by views: `grow.py @mine @one @two` | - | Choosing by subscriber count |
| Shared folder | about 100 | Several channels in [one link](https://telegram.org/tour/chat-folders), each shares it | fast, but [many forget the channel within a week](https://adtaf.online/blog/kak-nabrat-podpischikov-v-telegram-kanal) | Good pinned post first |
| Paid post elsewhere | ready door | One small test. Pay for views, not for subscribers | Russia: [30 to 50 roubles a reader](https://raskruty.ru/prodvizhenie-telegram-kanala.html) in broad topics, several hundred in narrow ones | Check the channel with `headcount.py` first |

Give every source its own invite link (channel settings). Without that you never learn what worked. If more than a third of the new readers leave within two days, that source was [wrong for you](https://raskruty.ru/prodvizhenie-telegram-kanala.html).

## What does harm
| Offer | What happens |
|---|---|
| Member adders and scrapers. The most starred "growth" code on GitHub | They push strangers into your chat from many accounts. Telegram limits accounts for [adding or writing to people who did not expect it](https://telegram.org/faq_spam). The README of a big one speaks of removing banned accounts from its pool |
| Bought subscribers, "100 free" lists | They do not read. Views stay flat, and anybody can count that |
| Mass messages to strangers | Same spam rule, and your own account is the one at risk |
| Comment bots | Look like spam because they are |

## Law
- **Russia, from 1 January 2027:** the competition authority treats advertising in Telegram as [not allowed](https://www.vedomosti.ru/technology/news/2026/12/14/1420513-fas-zapretit). A guide for advertisers counts [swaps as advertising too, even free ones](https://aldushin.ru/blog/fas-reklama-v-telegram-nezakonna), and names fines for both sides. Keeping a channel is still allowed. So with a Russian audience: no swaps or paid posts inside Telegram. Use search, comments and your own places.
- Many countries want paid posts marked as advertising.
- This is a summary, not legal advice.

## Search and "similar channels"
- **Telegram says:** similar channels are picked by [shared subscribers](https://telegram.org/blog/similar-channels). A new channel has none to share.
- **Reported by a news channel:** in 2023 Telegram's founder wrote that channels with many Premium subscribers rank higher and that your own country comes first. Since August 2024 [some harmless channels disappeared from search](https://tginfo.me/search-rules-change-2024-en/) for a time. There is no official way to appeal.

## Other tools
| Tool | What for | Know before |
|---|---|---|
| [slop-writer](https://pypi.org/project/slop-writer/) | Your own channel from the inside: where readers come from, who leaves, best hour | Needs a login. Its session file is a key to your account. Alpha |
| Telegram's own statistics | The same, without any tool | Only above a size Telegram sets |

Read about, not tried by us. Know a better one, or tried one? [Tell us](https://github.com/Mustafeez786/telegram-headcount/issues/new).
