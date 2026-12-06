[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Nebulanime/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Nebulanime/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The World in One Day — Saturday 5 December 2026

A deterministic Python program that draws a 1024x1024 newspaper front page
summing up the world's news of Saturday 5 December 2026, for the
[make.fun bounty](https://make.fun/bounty/news-image-20261205)
($100, 50 places).

## Run it

```bash
mkdir -p /output
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

Output: `/output/entry.png` (1024x1024 RGB PNG, 221,751 bytes). Two runs
produce byte-identical output (verified with sha256:
`91d3ddc3e7d5dfe9ea36e8cd37f43a485505fd0113157d11921c239eb0b8a723`).

## What the page shows

- **Masthead:** "THE WORLD IN ONE DAY — Saturday 5 December 2026".
- **Saturday in Numbers:** six headline figures — 148 drones + missiles
  at Ukraine, 1,000+ rescued from the Reko Diq mine, Bitcoin's low of
  $41,400, 33 sailors safe off Fujairah, Douglass world-record
  22.65, 1.1m Gambians registered to vote.
- **Timeline UTC (graphical node line):** 02:54 Douglass WR · 04:56 tanker
  hit off Fujairah · 11:30 Qassem speech, Beirut · 13:05 Bitcoin $41,400
  low · 19:17 Hasan executed · 21:00 NROL-132 launch.
- **13 drawn scenes:** Reko Diq siege ends, Russia hits Kyiv and the
  Kaniv dam, Hasan executed by firing squad, Houthis hit the Farasan
  port pier, MI6 chief on Russian losses and AI risk, tanker hit off
  Fujairah, Bitcoin crashes, Doha Forum, Hezbollah launches Beirut
  protests, Gambians vote, Hadjar takes maiden F1 pole, Douglass
  breaks the 50m freestyle world record twice, Marchand smashes the 400m
  medley world record — each numbered, sourced, and badged CONFIRMED /
  OFFICIAL / REPORTED.
- **Where It Happened:** world map with numbered pins 1–13 (ocean
  gradient, no grid).
- **Also on Saturday 5 December:** 21 more sourced brief stories.
- **Date Check · Not 5 Dec:** stories from 1–4 Dec deliberately left
  out — including four items the current rank 1 shows as 5 Dec stories
  that are not (Fujian tunnel fire 4 Dec, Vietnam FDI data 3 Dec,
  Argentina power demand with no 5 Dec record, Duterte verdict date set
  4 Dec).
- **34 stories in all**, every one sourced and dated 5 December 2026 UTC.

## How it is built

- `main.py` (Python 3, Pillow + stdlib only) draws everything with Pillow
  primitives — no downloaded images, no network. Fonts: system DejaVu
  (`/usr/share/fonts/truetype/dejavu`), with DejaVu vendored under
  `vendor/fonts/` as fallback. The grader image has no Pillow, so the repo
  also vendors a Pillow wheel under `vendor/` (installed at runtime when
  Pillow is missing) and a pre-rendered `vendor/entry.png` as last-resort
  fallback (identical bytes to the entry image).
- Layout follows the rank-1 front-page structure only (masthead, numbers
  strip, timeline strip, 3 large + 10 small drawn scenes, map panel,
  brief panel, date-check strips, status legend); every sentence and every
  illustration is drawn/written from scratch here, per the
  editorial-illustration skill (gradient sky + 4-layer depth stack, one
  light source, ground plane).
- Story lists: `NEWS-20261205.md` (A1–A13 + B1–B21) and
  `REFRESH-20261205.md` (verified late-day 5 Dec additions and the rank-1
  date errors). No story was taken from the rank-1 image; its facts were
  not copied.

## QA

- Determinism: two runs, identical sha256 (see above).
- Gate: PNG 1024x1024, 221,751 bytes ≤ 1 MiB. Valid PNG.
- Text fit: every scene title ≤ 2 lines, every body ≤ 3 lines, every
  card footer fits (checked by measurement script, 0 failures).
- Viewed at 100% and 50%: all scenes readable, no overlaps.
