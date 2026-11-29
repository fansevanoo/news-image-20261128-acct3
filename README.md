[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/competitions/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/fansevanoo/news-image-20261128-acct3/rank.svg)](https://make.fun/competitions/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/fansevanoo/news-image-20261128-acct3/reward.svg)](https://make.fun/competitions/news-image-20261128)

# The World Ledger — Saturday 28 November 2026

One image that sums up 28 November 2026's world news: **42 stories, 12 regions,
7 fields**, drawn as a region-led broadsheet newspaper.

- **3 top heroes** (Taiwan elections + nuclear referendum, ITLOS Falklands oil
  ruling, Victoria election landslide) + **5 + 5 region-desk scenes** = 13
  detailed layered-vector scenes.
- **World map "WHERE IT HAPPENED"** with 15 numbered dots (dot number = story
  number) and a 12-region index.
- **"THE DAY IN UTC"** timeline, **"THE DAY IN NUMBERS"** strip, **DATE CHECK**
  bar (stories excluded for wrong dates), and a footer naming every source.
- Every scene is a detailed flat-vector drawing (background + recognisable
  objects + highlights + key number in the picture) — no AI photos.

## Run

```sh
python3 main.py        # writes entry.png to $MAKEFUN_OUTPUT_DIR (default /output)
python3 build.py       # regenerates entry.png in this directory (needs Pillow)
```

`main.py` is stdlib-only: if Pillow is unavailable it copies the `entry.png`
shipped in this repo, so the program always produces a valid 1024×1024 image
and exits 0. Output is deterministic — repeated runs produce identical bytes.

## Facts (all verified against Reuters / AP / BBC / AFP / Al Jazeera / ABC /
UN News and other named sources, 28 Nov 2026)

- Kunar school blast: **10 killed, 110 injured** (updated toll).
- Myanmar wedding airstrike: 21 dead incl. 5 children; second strike in
  Rakhine (Mrauk-U): 9 dead.
- Russia's "1,246 drones downed overnight" is labelled **(claim)** — asserted
  by Russia's Defence Ministry, not independently verified.
- Taiwan: KMT 11, DPP 10; nuclear referendum passed 7,434,677 to 4,557,768.
- Victoria: Coalition 48 of 88 seats; Jess Wilson, first woman premier.
- Black Friday online sales: $13.1bn, +11.1%.

## License

MIT — see [LICENSE](LICENSE).
