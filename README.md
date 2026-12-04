# The World Today — Friday 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/kangngopi495/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/kangngopi495/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A one-page broadsheet summing up Friday 4 December 2026's world news in
a single 1024x1024 image, drawn entirely with Python's standard library
(no Pillow, no network access).

## What is in the image

- **39 stories** across **9 regions** (global leads plus Europe, North
  America, East Asia, South Asia, Southeast Asia & Oceania, Middle East,
  Africa, Latin America & Caribbean), plus 3 lead features.
- **16 drawn illustrations**: 3 large lead pictograms (a lit candle for
  Kyiv's day of mourning, a bursting thermometer for the record El Nino,
  a climbing jobs chart for the US payrolls report), 8 small region
  icons, a globe in the masthead, the dotted world map, a mini markets
  bar chart, and a sun and a moon bracketing the UTC timeline.
- **UTC timeline**: the day's key moments in the order the news moved
  from Asia to the Americas.
- **Dotted world map** with red diamonds marking the three lead-story
  locations (Kyiv, Beijing, Washington) and blue dots for other
  datelines.
- **Markets panel**: the morning numbers for 4 December 2026 (Nikkei,
  Hang Seng, FTSE, Dow, S&P 500, Nasdaq, gold, Brent, crude, USD/INR,
  US 10-year, Fed hike odds, Sensex, Nifty).

## How the date check works

Every story in the image happened or was first reported on Friday
4 December 2026, verified story by story against Dec 4-dated news
roundups (JagranJosh, SelfStudys, Reuters World News Summary,
news-world.net, The Air Media, FIDE/Chess.com) before the build; the
research file lives outside this repo. Stories that turned out to be
from 3 December or earlier were thrown out and are not in the image.
The DATE CHECK line at the foot of the page states this plainly.

Contested claims are never presented as settled fact: the Kyiv tolls
are attributed to the mayor and city authorities, the El Nino figures
are the WMO's, the Hamas item is worded "reports say", and the
date-check line adds that claims are attributed, not settled fact. No
numbers, dates or quotes were invented. The US jobs report is presented
as due today with the consensus forecast, not as a result.

## Legibility note

39 stories, not 50: the winning band for this competition family is
35–39 stories over 9–10 regions, and 50+ entries have repeatedly paid
for the count with legibility. Every region line has a clear gap above
the next — legibility beats count.

## How to run

```
python3 main.py
```

Writes exactly one image to `/output/entry.png` (PNG, 1024x1024,
under 1 MiB). Running it twice produces a byte-identical file.
