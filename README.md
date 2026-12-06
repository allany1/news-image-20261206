[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/allany1/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/allany1/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The World in One Day — Sunday 6 December 2026

One image that sums up Sunday 6 December 2026: **36 dated, sourced
stories from 6 continents**, drawn as a newspaper front page.

![The World in One Day — 6 December 2026](entry.png)

## What is on the page

- **11 front-page story cards**, each with its own drawn scene — an F-16
  down in the Strait of Hormuz, five tankers ablaze, a Houthi drone
  intercepted over Riyadh, the Fujian tunnel fire that killed 26, the
  Reko Diq mine attack, Gambia counting its marble votes, a water-cannon
  clash in the South China Sea, US jobs, Bitcoin under $42,000, the MI6
  toll from Ukraine, and the Fort Hood firing-squad execution.
- **THE DAY IN UTC** — five moments from the day, hour by hour.
- **SUNDAY IN NUMBERS** — six big figures, each keyed to its story.
- **WHERE IT HAPPENED** — a world map with numbered pins for the
  11 front-page stories.
- **ALSO ON SUNDAY** — 25 more dated briefs, plus four extra pictured
  scenes (the marble vote, the corgis, Barça 4-1, the shark).
- **DATE CHECK** — the prior-day items we deliberately left out, and
  what each status chip means. Every one of the 36 items is dated
  6 December 2026 and carries its source.

## How it was built

`stories.json` holds the 36 stories (title, summary, why it matters,
source, status, scene). `render.py` (Python + Pillow, no network) draws
the 1024×1024 page from it — re-running it produces byte-identical
output. `main.py` copies the repo's single PNG to `/output/entry.png`.

```sh
python3 render.py   # rebuild entry.png from stories.json
python3 main.py     # copy entry.png to /output/entry.png
```

## The bounty

Entry for the make.fun bounty
[Sum up 6 December's world news in one image](https://make.fun/bounty/news-image-20261206)
— $100 shared by the top 50 entries. Try make.fun yourself:
https://make.fun/r/33e6nwxp

## License

MIT — see [LICENSE](LICENSE).
