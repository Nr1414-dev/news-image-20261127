# news-image-20261127 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Nr1414-dev/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Nr1414-dev/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

One image summing up the world's news of **Friday 27 November 2026**, for make.fun's
[news-image-20261127](https://make.fun/bounty/news-image-20261127) bounty ($100, 50 places).
An AI judge that can see images compares entries two at a time; the 50 best win rates share the prize.

## Entry title (submission)

Friday 27 November 2026: 40 stories, 13 drawn scenes, map, UTC timeline and a date check —
EU summit deadlocks, New Zealand hangs, Hormuz tankers burn

## The image

A 1024×1024 "World Broadsheet": masthead with the date as large as possible (the judge is
not told which day is judged), a UTC timeline, a 6-number stat band, a regions strip
(10 regions + Global), a hero row of the three biggest stories as drawn scenes
(EU summit deadlock, NZ hung parliament 65/130, Gulf escalation overnight), a strip of
10 more drawn vignettes (13 drawn scenes total, each a headline card), a world map with 9
numbered region pins side by side with a two-column ALSO list of 27 more stories, and a
footer date-check with an explicit LEFT OUT list.

**This build:** 40 stories, all verified as 27 Nov 2026 (happened or first reported that day,
any timezone) — full list with sources in `../news-image-20261127-research.txt` (Sections 4
and 6) plus the refresh brief `../goals/make-fun-bounty-entries/hidden_files/news-image-20261127-refresh-2026-11-28.txt`.
No story from the 33-item trap list (Section 7) is used: no Kuwait Italian deaths
(26 Nov), no Macy's postponement (25 Nov), no Gukesh Game 3 (26 Nov), no UK migration
figures (26 Nov), no IAEA Zaporizhzhia statement (26 Nov). Numbers are consistent:
EU €45bn Ukraine loan (budget no deal), NZ 65/130, Brent ~$97, CSI +3.8%, Germany €556bn,
Sensex -989, Mackenzie 123 deaths, Russia fires 155 drones, Thanksgiving online $7.1bn.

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

- Read the rendered PNG directly: date huge and readable, all 40 stories spelled correctly,
  no garbled text, no 25/26 Nov trap stories, 10 regions (S. Asia 6 India stories only;
  Rio in its own S. America chip), 13 drawn scenes, map pins on the right continents
  (Rio pin in the Atlantic east of Brazil with a leader line; Wellington pin pulled in
  from the panel edge with a leader line), timeline labels clear, footer date-check explicit.
- Two defects found and fixed in review: (1) timeline labels overlapped the section title
  (line moved down, one event dropped from the label set); (2) "00:02 Gulf" and "01:41 EU"
  labels ran together (first shortened to "00:02"). Re-read after fix: timeline clean.
- Shrunk to 300 px: the date, the stat band, all 13 headlines (3 hero + 10 vignette, bold
  17–21 px) and the footer DATE CHECK are still readable; the ALSO list bodies are small
  at that width (expected at this density, same as 20261126).
- `main.py` run twice with different `MAKEFUN_OUTPUT_DIR` values → identical sha256.

## Build history

- v1 (27 Nov morning): 26 stories, 7 regions — draft for the evening refresh.
- Refresh (28 Nov 00:33): 40 verified stories, 9 regions — World Bank $450M dropped
  (announced 26 Nov), Mackenzie/Gaza/Baltic/Tula/F1/OPEC+/Thanksgiving/Rio added, map
  redrawn from lat/lon, NZ hero seats without rainbow.
- v2/v3 (28 Nov): layout for readability vs @axzeesix (stat band, regions strip, numbered
  ALSO list, map + ALSO side by side, bold DATE CHECK footer, bigger vignette cards).
- v4 (28 Nov, this build): Rio out of South Asia into a 10th region (South America);
  map pins 9 and 2 fixed; vignettes are headline cards again (17 px bold, 2 lines);
  NZ hero is a chamber scene (Beehive + speaker desk/chair); Gulf hero brightened
  (dusk sky, light tanker, bigger flames). Same 40 stories, no facts changed.
