# THE WORLD IN ONE PAGE — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b61-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b61-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up world news on Thursday 26 November 2026: **50 stories**
(3 heroes + 10 cards + 37 ALSO). Layout V59: a vertical timeline rail on the
left 28%, three stacked hero bands, a 2×5 card grid, a lon/lat world-map
strip with 12 pins, and a 3-column ALSO section, with a DATE CHECK of stories
deliberately left out because they are not 26 November news.

## Heroes

1. **Macy's 100th Thanksgiving Parade delayed by storm** — first weather
   postponement ever; rescheduled Saturday 28 Nov, 08:30 ET.
2. **IRGC claims 2 tankers hit by mines in the Strait of Hormuz** — a
   supertanker said to carry 2M barrels; the claim is unconfirmed.
3. **Trump tariffs: markets rebound** — the salvo is seen as milder than
   feared; duties will not stack on July's duties.

## Revision (27 November 2026)

Zoom-check fixes over the first build: the Iowa lead-azide detonation is
now tagged `[CL]` and dated "25 Nov" (it happened 25 Nov); the GAZA, BOGOR
and RUSSIA cards are now `[C]` (confirmed facts), while the NETANYAHU card
stays `[R]`; the hero-3 art no longer draws a sub-caption over the bars and
the "▲ +1.6%" label is pinned clear of the tallest bar (asserted gap ≥2px).

## Tags

- `[C]` CONFIRMED · `[R]` REPORTED · `[CL]` CLAIM / 25 NOV EVENT
- Every 25 November event is tagged `[CL]` and dated "25 Nov".

## Files

- `entry.png` — the rendered image (1024×1024, built by `gen.py`).
- `gen.py` — Pillow renderer used at build time only; every string is
  measured with PIL font metrics and asserted to fit, nothing is truncated.
- `main.py` — stdlib-only entry point: copies `entry.png` to
  `MAKEFUN_OUTPUT_DIR`. It never imports Pillow.

## Verification

- `entry.png` SHA-256:
  `ae9719e1296657e8f3ffc993d72c50e5e4fa0c22ffbc3b6f5ea12e4fa4aa5598`
- `entry.png` size: 193251 bytes
- Dimensions: 1024×1024
- Story count: 50 = 3 heroes + 10 cards + 37 ALSO (map pins and timeline
  items are not stories and are never counted).
- Stdlib-venv simulation: run `main.py` in a venv without Pillow, from a
  different working directory, with an empty output directory; the copy
  must exit 0 and its SHA-256 must match the value above.
