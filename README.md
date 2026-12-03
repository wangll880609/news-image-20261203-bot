# Thursday 3 December 2026 — The World in One Day

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/wangll880609/news-image-20261203-bot/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/wangll880609/news-image-20261203-bot/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A single 1024x1024 PNG that sums up the world's news of Thursday
3 December 2026, drawn from scratch by `main.py` (Python 3 standard
library only: no network, no clock, no randomness, no external files).

## How to run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
python3 main.py                            # writes /output/entry.png
```

Two runs write byte-identical files: every pixel is computed from fixed
constants, and the PNG encoder uses a fixed compression level with no
timestamps anywhere in the output.

## What is on the page

- **Masthead** — the date the picture sums up, in large type:
  THURSDAY 3 DECEMBER 2026.
- **Lead story** — Kim Jong Un ends his first state visit to China
  (1–3 December): the first state visit by a North Korean leader in
  44 years, talks and a banquet with Xi, then home by armoured train.
- **Nine stories** — Trump on the $1.5tn defence budget; King Charles
  condemning attacks on churches and mosques; Germany stepping up aid
  to Ukraine; the Ghouta sarin suspect extradited; Hasina vowing to
  return by land on 16 December; California suing Kalshi; the BBC
  review of its Israel–Gaza coverage; 41 elephants dead of thirst in
  the Central Kalahari; November as the first month past 2C.
- **Also today** — the Pantone Aqua Splash show opening in Miami,
  Sinner out 4–6 months after knee surgery, Humphreys in intensive
  care after a crash in Colombia, the wildlife crossing opening over
  Highway 101, French poverty at its highest since 1996, and the UN
  famine warning for three countries.
- **Footer** — ALL STORIES CHECKED AGAINST REPORTS OF 2-3 DEC 2026.

16 stories in total, across Asia, Europe, North America, South
America and Africa, and across politics, war, justice, climate,
sport and culture.

## Date policy

Inclusion rule: an event that happened on 3 December 2026, or an
event first reported in the news cycle of the evening of 2 December
to 3 December. Events that happened on 2 December are worded as
follow-ups (reported, announced, handed over) and are never claimed
to have happened on 3 December. Stories verified as belonging to
earlier dates were left out entirely.

## How it is drawn

`main.py` builds the picture pixel by pixel on a 1024x1024 canvas:
a hand-built 5x7 bitmap font (uppercase, digits and punctuation),
filled rectangles, lines, circles and scanline polygons for the small
pictograms (train, rocket, crown, flags, scales, ballot box,
courthouse, television, sun and cracked earth, thermometer), and a
hand-rolled PNG encoder (zlib + CRC32). Nothing is copied from a
photograph and no text is pasted in as an image.

## Verification (local, before any submission step)

- Two runs into different output directories: identical SHA-256.
- PNG signature correct; 1024x1024; 23,283 bytes (limit 1,048,576);
  all chunk CRCs valid; file ends at IEND.
- Every wrapped line checked against its box: headlines at most
  20 characters a line, tile bodies at most 24 characters a line and
  3 lines, "Also today" items at most 2 lines. Rendered at full size
  and at 300 pixels across and read through for overflow or cut-off
  words.

## Not done here

This is the build step only. No repository was created, no `git`
or `gh` command was run, and no bundle, check or submit step was
run. Those steps belong to a later session.

---

<sub>Entered on [make.fun](https://make.fun/?ref=2459v11p&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
