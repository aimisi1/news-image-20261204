# The World in One Day — 4 December 2026

[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/aimisi1/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/aimisi1/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

An entry for the [make.fun](https://make.fun) news-image-20261204
competition: sum up 4 December 2026's world news in one image.

The image is a dense 50-story newspaper broadsheet. The masthead reads
"FRIDAY 4 DECEMBER 2026" above the title "THE WORLD IN ONE DAY". The lead
panel covers the day's biggest story — Iran's Revolutionary Guard Navy
claiming that three oil tankers struck mines in the Strait of Hormuz,
framed as an unverified claim, with a hand-drawn illustration of the
strait. Below it, 49 more stories fill a 7 x 7 grid spanning the Middle
East, Ukraine, US politics and markets, Europe, Asia, Africa, Latin
America, technology, science, sport and culture: the Sarov blast, John
Bolton's sentencing, Trump's 63 pardons, the US jobs report, Nvidia's
slide, TSMC's $100bn US expansion, Lagarde's election as WEF chair, and
Bitcoin falling below $50,000 intraday.

## How it is built

`main.py` is a single self-contained Python 3.13 program using only the
standard library. It implements its own PNG encoder (`zlib` + `struct`)
and renders all text from a small 5x7 bitmap font defined inside the
file, so it needs no font files, no packages and no network access. Run
it and it writes one deterministic 1024x1024 PNG to `/output/entry.png`:

```sh
python3 main.py
```

Running it twice produces a byte-identical file. The entry image is at
most 1 MiB.

## License

MIT — see [LICENSE](LICENSE).
