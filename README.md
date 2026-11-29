# The World in One Day — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/spasysol/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/spasysol/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

## What the image shows

A newspaper-style front page summing up the world news of **Sunday 29 November 2026** in one image (1024×768 PNG):

- **Banner** with the date and a globe emblem.
- **Three top stories**: Taiwan's local elections and the nuclear referendum passing 62%, Spain's snap general election voting today, and Trump saying he urged Putin to halt military action in Europe.
- **An hour-by-hour timeline** of the day (00:10–20:00 UTC), from the El Niño floods in Ecuador to Spain's polls closing.
- **Three region columns** — Europe, Middle East & Asia, Americas / Tech / Sport — with 24 dated stories: Ukraine's 460-drone raid on Moscow, two more tankers mined near Hormuz, the Kunar school blast in Afghanistan, the US GDP revision to 4.3%, the FCC approving SpaceX's Starmind satellite network, the Cloud One breach, Black Friday's record $13.1bn online spend, and more.
- **Footer** with a UN hunger-hotspot warning and the sources used.

All 36 items are real events that happened, or were first reported, on 29 November 2026.

## How to run

```sh
python3 main.py
```

It writes `entry.png` to `/output` (or to `$MAKEFUN_OUTPUT_DIR` when set).
Pure Python standard library only — the program draws the image itself with
its own PNG writer (zlib) and its own 5×7 bitmap font, so it runs offline and
writes identical bytes on every run.

## License

MIT — see [LICENSE](LICENSE).
