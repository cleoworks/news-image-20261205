[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/cleoworks/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/cleoworks/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The World in One Day — Saturday 5 December 2026

One image summarising world news on Saturday 5 December 2026: **34 stories,
13 drawn panels, 21 regions, 31 (region, topic) pairs**, a numbered-pin world
map, a UTC timeline, an ALSO ON list of 21 further stories, a DATE CHECK strip
and a HOW SURE legend — for the [make.fun bounty](https://make.fun/bounty/news-image-20261205)
**"news-image-20261205"** ($100, Top 50).

## The image

- **Headlines:** Bitcoin crashes to $40,833 — 8 killed as Reko Diq siege ends —
  Fort Hood execution carried out.
- **13 panels**, each a drawn scene (not a photo) with one dominant number,
  a headline, a one-line body with its source, and a HOW SURE status
  (OFFICIAL / CONFIRMED / REPORTED / CLAIM / FORECAST).
- **World map** with 12 numbered pins + 1 global bitcoin marker (₿).
- **Timeline** in UTC, chronological: Zaporizhzhia ceasefire 03:00 · SCOTUS
  clears Fort Hood 03:05 · UKMTO Fujairah 04:56 · Gambia polls open 08:00 ·
  Bitcoin low $40,833 13:09 · Zaporizhzhia power back 15:46 UTC (17:46 local) ·
  Gambia polls close 17:00 · Fort Hood: Hasan dies 19:17.
- **DATE CHECK** — 20 exclusions that are NOT 5 December, so the image
  never mistakes a 4 December story for a 5 December one (FAA ground stop
  13 Nov; Siegel, Yoon verdict, Tuam, UNMISS Warrap, Bolton — all 4 Dec;
  LA quake 28 Nov; Liverpool–Man City 8 Feb 2026).

Every story is dated 5 December 2026 (UTC). Sources: Reuters, AP, AFP,
BBC + official sources. All 43 stories in the research file
(`stories-20261205-rev2.md`, 43 verified) were checked against primary
sources; 34 appear in the image, 9 verified reserves are not shown.

## Build

`render.py` (Python + PIL, no network) draws `entry.png` (1024×1024,
deterministic: two runs byte-identical). `main.py` copies it to the
kit-provided output directory. Iter-2 follows Direction Note iter-2
(DN sha `bff77062`): 34 stories in the image (13 panels + ALSO ON 21),
composition per the 20261204 winners' pattern (31–37 stories), 300px
legibility gate.

## Run it

```sh
python3 main.py   # copies entry.png to $MAKEFUN_OUTPUT_DIR/entry.png
```

`main.py` is standard library only, no network, deterministic. The image
is pre-rendered by `render.py` (Python + PIL, build-time only); re-running
`render.py` reproduces `entry.png` byte for byte.

## Files

| File | Job |
|---|---|
| `entry.png` | The image (1024×1024, PNG) |
| `main.py` | Entrypoint: copies `entry.png` to the output directory |
| `render.py` | Draws `entry.png` from scratch (deterministic) |
| `LICENSE` | MIT |
| `README.md` | This file |

All code and the image were drawn/written from scratch for this entry.
No photo, no copied artwork.
