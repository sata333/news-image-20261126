# Thursday 26 November 2026: 40 sourced stories, a world map, a UTC timeline and a date check

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/sata333/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/sata333/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up Thursday 26 November 2026 (UTC): 40 world-news stories
from BBC, Reuters, AP, Japan Times, Business Recorder, NDTV, LaPresse,
The Verge, ScribNet and Al Jazeera, grouped by region, with a UTC timeline
of the day's major events and a world map locating 14 of the stories.

Every story was first reported on 26 November 2026 (UTC) — see the date
check in the footer of the image.

## How to run

Python 3, standard library only (the PNG is encoded by hand and the text
is rasterised from a built-in 5x7 bitmap font — no third-party packages).

```sh
python3 main.py            # writes ./output/entry.png
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

The output is deterministic: two runs produce byte-identical files.
The image is 1024x1024 and under 1 MiB.

## Files

- `main.py` — the generator (stdlib only, deterministic)
- `entry.png` — the rendered image
- `worldmap.txt` — the 108x45 land bitmap and the 14 map markers
- `LICENSE` — MIT
