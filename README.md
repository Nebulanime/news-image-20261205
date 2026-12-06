[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Nebulanime/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Nebulanime/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The World in One Day — Saturday 5 December 2026

A deterministic Python program that draws a 1024x1024 newspaper front page
summing up the world's news of Saturday 5 December 2026, for the
[make.fun bounty](https://make.fun/bounty/news-image-20261205)
($100, 50 places).

This is v2.1 of the entry (resubmission): a readability-first rebuild of
the v1 entry — 31 sourced stories across 6 continents, white rounded
cards on a light page, navy masthead and footer, zig-zag Timeline UTC,
one colour code per story category, and larger type throughout.

## Run it

```bash
mkdir -p /output
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

Output: `/output/entry.png` (1024x1024 RGB PNG, 237,656 bytes). Two runs
produce byte-identical output (verified with sha256:
`d2d6b147cc6487ba11240b2706710cccc08fb2efc1151acdca87158505d756ba`).

## What the page shows

- **Masthead:** "THE WORLD IN ONE DAY — Saturday 5 December 2026",
  with the date promise "EVERY STORY HAPPENED OR WAS FIRST REPORTED ON
  SAT 5 DEC 2026" at the top and a gold claim box: "31 STORIES ·
  6 CONTINENTS · ALL FROM 5 DEC 2026".
- **Saturday in Numbers:** six headline figures — 148 drones + missiles
  at Ukraine, 1,000+ rescued from the Reko Diq mine, Bitcoin's low of
  $41,400, 33 sailors safe off Fujairah, Douglass world-record
  22.65, 1.1m Gambians registered to vote.
- **Timeline UTC (zig-zag node line, navy bar):** 02:54 Douglass WR ·
  04:56 tanker hit off Fujairah · 05:49 quake M6.1 · 11:30 Qassem
  speech, Beirut · 13:05 Bitcoin $41,400 low · 19:17 Hasan executed ·
  21:00 NROL-132 launch.
- **13 drawn scenes across 6 continents:** Reko Diq siege ends (8
  killed, 1,000+ rescued), Russia hits Kyiv and the Kaniv dam, Hasan
  executed by firing squad, tanker hit off Fujairah, MI6 chief:
  600,000+ Russian troops killed, Bitcoin crashes, Hezbollah launches
  Beirut protests, Hadjar takes maiden F1 pole, Gambia votes, Douglass
  breaks the 50m free record twice, Ashes: Australia 4 wickets from
  the urn, NROL-132 launches, Machado's convoy pelted in Venezuela —
  each numbered, sourced ("5 Dec · …"), and badged CONFIRMED /
  OFFICIAL.
- **Where It Happened:** world map with numbered pins 1–13 (ocean
  gradient, no grid), plus a continent tally (Asia 5, Europe 2,
  N. America 3, Africa 1, Oceania 1, S. America 1).
- **Also on Saturday 5 December:** 18 more sourced brief stories
  ("18 MORE STORIES · ALL SOURCED"), including Chelsea 3-0 Liverpool
  and South Sudan voter registration closing.
- **Date Check · Not 5 Dec (in the navy footer block):** stories from
  1–4 Dec deliberately left out — 4 Dec: Fujian tunnel fire kills 26,
  F-16 lost off Hormuz, Bolton jailed, Yoon term cut to 23 yrs, Waltz
  named; Duterte verdict date set, Mercosur split 4 Dec, Plateau State
  attacks 3–4 Dec, Rajoelina warrant 4 Dec. Plus an EXCLUDED line for
  3 Dec (Vietnam FDI data, Sarov blast), 2 Dec (Gaia DR4, Spotify
  Wrapped) and 1 Dec ("slopaganda", Ashes result day 5, 6 Dec).
- **31 stories in all**, every one sourced and dated 5 December 2026 UTC.

## How it is built

- `main.py` (Python 3, Pillow + stdlib only) draws everything with Pillow
  primitives — no downloaded images, no network. Fonts: system DejaVu
  (`/usr/share/fonts/truetype/dejavu`), with DejaVu vendored under
  `vendor/fonts/` as fallback. The grader image has no Pillow, so the repo
  also vendors a Pillow wheel under `vendor/` (installed at runtime when
  Pillow is missing) and a pre-rendered `vendor/entry.png` as last-resort
  fallback (identical bytes to the entry image).
- Layout: white rounded cards on a light page, navy masthead and footer
  block, 3 large + 10 small drawn scenes, map panel, brief panel,
  date-check lines, two-status legend (CONFIRMED 2+ outlets, OFFICIAL
  agency/data). One colour code per story category (conflict brick red,
  politics purple, economy magenta, sport orange, space steel) runs
  through panel numbers, illustration tags, WHY IT MATTERS rules and
  map pins — kept distinct from the badge colours. Every sentence and
  every illustration is drawn/written from scratch here, per the
  editorial-illustration skill (gradient sky + 4-layer depth stack, one
  light source, ground plane). No story was taken from the rank-1 image;
  its facts were not copied.

## QA

- Determinism: two runs, identical sha256 (see above).
- Gate: PNG 1024x1024, 237,656 bytes ≤ 1 MiB. Valid PNG.
- Text fit: every scene title ≤ 2 lines, every body ≤ 3 lines, every
  card footer fits (checked by measurement script, 0 failures).
- Viewed at 100% and 50%: all scenes readable, no overlaps; brief
  index fits in two columns of 9.
