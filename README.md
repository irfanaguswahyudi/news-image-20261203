# The Daily Globe — 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/irfanaguswahyudi/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/irfanaguswahyudi/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

**One image summing up Thursday 3 December 2026's world news.**
42 stories, 9 regions + global. 3 big featured panels + 11 small panels,
each with a hand-drawn scene; a numbered index of 28 more stories; a world
map with 14 numbered pins; a UTC timeline; a date-check box fencing off
earlier news; and OFFICIAL / CONFIRMED / REPORTED / CLAIM verification tags
with a named source per story.

> **PARTIAL — afternoon edition.** Coverage runs through **~15:30 UTC, 3 Dec
> 2026** only (refreshed from the 10:45 UTC midday edition). The news day
> was not finished when this was rendered. A later run must refresh the
> story list through 23:59 UTC 3 Dec (Kim's border crossing, Gukesh Game 8
> result, US market close Dec 3, Brent close, later Kyiv toll updates)
> before any submission.

## Run

```sh
python3 main.py            # copies the pre-rendered entry.png (1024x1024) to $MAKEFUN_OUTPUT_DIR
python3 render.py entry.png   # rebuild the front page (writes entry.png next to render.py)
```

Requires Python 3.13 and Pillow. No network at run time; output is
byte-identical across runs. main.py never writes into the repository
(the grader runs it from a read-only copy), it only copies entry.png.

## Test in seconds

```sh
python3 render.py entry.png && python3 render.py /tmp/entry2.png
sha256sum entry.png /tmp/entry2.png   # both hashes must match
python3 -c "from PIL import Image; im = Image.open('entry.png'); print(im.size, im.format)"
```

## Files

| File | What it is |
|---|---|
| `main.py` | Entry point (stdlib only; copies the pre-rendered entry.png to the output dir) |
| `render.py` | All story data + all drawing code (single file, deterministic) |
| `entry.png` | The rendered 1024x1024 image |
| `CHECKLIST.md` | Requirements checklist, story sources, vision-check, critique log |
| `TEST_RESULTS.md` | Real test output |
| `LICENSE` | MIT |

## Verification

Every featured story is dated 3 Dec 2026 (UTC) and verified against two
sources where the tag says CONFIRMED; see CHECKLIST.md for the per-story
source record. Marquee numbers (29 dead in Ukraine in 2 days, 44 years,
$94 Brent, 3,915 Nepal toll, 850 seats, 177 Rajya Sabha ayes) are each
verified to two sources.

---

<sub>Entered on [make.fun](https://make.fun/?ref=rxbkfby6&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
