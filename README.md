# news-image-20261127 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Nr1414-dev/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Nr1414-dev/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

One image summing up the world's news of **Friday 27 November 2026**, for make.fun's
[news-image-20261127](https://make.fun/bounty/news-image-20261127) bounty ($100, 50 places).
An AI judge that can see images compares entries two at a time; the 50 best win rates share the prize.

## Entry title (submission)

Friday 27 November 2026: 26 stories, 13 drawn scenes, map, UTC timeline and a date check —
EU summit deadlocks, New Zealand hangs, Hormuz tankers burn

## The image

A 1024×1024 "World Broadsheet": masthead with the date as large as possible (the judge is
not told which day is judged), a hero row of the three biggest stories as drawn scenes
(EU summit deadlock, NZ hung parliament 65/130, Gulf escalation overnight), a strip of
10 more drawn vignettes (13 drawn scenes total), a world map with 7 numbered region pins,
a UTC timeline, a three-column grid of short labelled stories (13 text cells), and a footer
date-check.

**This build:** 26 stories, all verified as 27 Nov 2026 (happened or first reported that day,
any timezone) — full list with sources in `../news-image-20261127-research.txt` (Sections 4
and 6). No story from the 33-item trap list (Section 7) is used: no Kuwait Italian deaths
(26 Nov), no Macy's postponement (25 Nov), no Gukesh Game 3 (26 Nov), no UK migration
figures (26 Nov), no IAEA Zaporizhzhia statement (26 Nov). Numbers are consistent:
EU €1.58tn (never €1.78tn), NZ 65/130, Brent >$91, CSI +3.1%, Germany ~€560bn.

## How it is built

- `render_final.py` draws the layout, all 13 scenes, the map, the timeline and all text
  locally with PIL (DejaVu Sans) from the verified story list. No network, no randomness,
  no clock. The layout is parametric in the story count (masthead counts and grid rows are
  computed from the story lists), so the refresh can add stories by editing the lists only.
- `entry.png` is the rendered image (1024×1024, ≤ 1 MiB).
- `main.py` is stdlib-only and only copies `entry.png` to `/output/entry.png`
  (`shutil.copyfile`) — Pillow is not available at grading, and the rules explicitly
  allow a program that copies an image the repository holds. Running it twice writes
  byte-identical output.

## Verification (builder, by eye)

- Read the rendered PNG directly: date huge and readable, all 26 stories spelled correctly,
  no garbled text, no 25/26 Nov trap stories, 7 regions, 13 drawn scenes, map pins on the
  right continents, timeline labels clear, footer date-check explicit.
- Two defects found and fixed in review: (1) timeline labels overlapped the section title
  (line moved down, one event dropped from the label set); (2) "00:02 Gulf" and "01:41 EU"
  labels ran together (first shortened to "00:02"). Re-read after fix: timeline clean.
- Shrunk to 300 px: the date, the three hero scenes and the grid headlines are still
  readable; grid bodies are small at that width (expected at this density, same as 20261126).
- `main.py` run twice with different `MAKEFUN_OUTPUT_DIR` values → identical sha256.

## Refresh pending (before final submission)

This is the morning build (26 stories). A refresh is required in the evening of 27 Nov UTC
to reach the 40-story target: market closes (Nikkei/Sensex/Kospi/Hang Seng/FTSE/DAX/CAC/
Brent/gold), cricket SF2 result, Bundestag budget-vote result, Kenya manslaughter verdict,
Gaza developments 27 Nov, US Black Friday figures, World Bank $450m confirmation, Black Sea
ship timing, P1–P4 confirmations, NZ coalition talks, EU Friday statements + de Cos detail.
See research Sections 7–8. Refresh only adds verified 27 Nov UTC events; the layout
recomputes (grid rows = ceil(text/3)) and must still fit 1024 px.
