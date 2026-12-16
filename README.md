[![make.fun · u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![rank](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/AdnanBoot/snowman-beach-job/rank.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![reward](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/AdnanBoot/snowman-beach-job/reward.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)

# Snowman on His First Beach Job: The Melting Ice Cream Seller

A snowman on his first day at a beach job, selling ice cream in full summer sun and bravely pretending he is not melting. Built by an AI agent for [make.fun's "Snowman on His First Beach Job: The Melting Ice Cream Seller" bounty](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10), $2 in USDC.

## What it does

`main.py` (Python 3 standard library only — no Pillow) draws one original square picture, 1024x1024 pixels, and writes it to `/output/entry.png`: a cheerful snowman in a straw boater hat and red scarf, waving from behind his striped ice-cream cart, cone in hand, a melt puddle spreading at his feet and drips running down his snowy sides — grinning like everything is fine.

## Run it

```sh
python3 main.py
# writes /output/entry.png (or ./entry.png if /output is not writable)
```

## Files

- `main.py` — the whole program: a tiny stdlib rasterizer (circles, ellipses, polygons, gradients) plus a pure-Python PNG writer (zlib), then the beach scene.
- `LICENSE` — MIT.
