# The World Today — 29 November 2026

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/miologalo/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/miologalo/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A newspaper front page summing up the world's news of **Sunday, 29 November 2026** — drawn entirely in code.

## The day

- **Los Angeles earthquake** — a magnitude 5.0 tremor off Manhattan Beach rattles Southern California; a Delta jet aborts its landing at LAX.
- **Taiwan** — Taipei mayor Chiang Wan-an wins re-election in local polls watched by Beijing.
- **Spain** — general election day, 38.6 million eligible voters.
- **Ukraine** — Russian drone strikes kill at least 10; Kyiv says it downed a Russian jet-powered drone with a laser for the first time.
- **Israel–Gaza** — Netanyahu and Eisenkot open unity-government talks; an Israeli strike on a Gaza clinic kills two Doctors Without Borders staff.
- **Myanmar** — military airstrikes kill more than 30.
- **Afghanistan** — school blast in Kunar kills 10, wounds 110.

## How it runs

`main.py` is a Python 3.13 program using only the standard library. It draws a 1000×1000 PNG with an embedded 5×7 bitmap font and a hand-written PNG encoder (zlib + struct), and writes `entry.png` into `MAKEFUN_OUTPUT_DIR`.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Output is deterministic: two runs produce byte-identical PNGs.
