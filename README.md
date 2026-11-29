[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/competitions/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/fansevanoo/news-image-20261128-acct3/rank.svg)](https://make.fun/competitions/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/fansevanoo/news-image-20261128-acct3/reward.svg)](https://make.fun/competitions/news-image-20261128)

# The World Ledger — Saturday 28 November 2026

One image that sums up 28 November 2026's world news: **42 stories, 12 regions,
20 fields**, drawn as a region-led broadsheet newspaper.

- **3 top heroes** (Taiwan elections + nuclear referendum, ITLOS Falklands oil
  ruling, Victoria election landslide) + **5 + 5 region-desk scenes** = 13
  detailed layered-vector scenes.
- **World map "WHERE IT HAPPENED"** with 15 numbered dots (dot number = story
  number), a numbered place list under the map, and a coloured region pill
  strip with story counts (total 42) under the numbers strip.
- **"THE DAY IN UTC"** timeline, **"THE DAY IN NUMBERS"** strip (now 7
  columns incl. 13 DRAWN SCENES), **DATE CHECK** bar (stories excluded for
  wrong dates), and a footer naming every source and defining all four
  status tags (OFFICIAL / CONFIRMED / REPORTED / CLAIM).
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

## v4 (29 Nov 2026, revisi dari v3 setelah studi top 1 kevin 99.22% dan
top 2 vivid-heron 99.16%)

- Semua 13 scene diperkaya: hero Taiwan + Taipei 101, 3 pemilih, bendera,
  2 pesawat; hero Falklands + kapal suplai, 2 penguin, ITLOS 18–3;
  hero Victoria + skyline Melbourne, trem, kerumunan; tiap scene kecil
  +3–6 elemen (ambulans LA, tandu Kunar, jet Myanmar, bulan sabit Saudi,
  Arc de Triomphe, tribun Brentford, podium Qatar, gubuk Rakhine).
- FIELDS dihitung ulang JUJUR per TOPIK = 20 (bukan data field):
  Elections, Referendum & nuclear power, Law & courts, Oil & energy,
  Earthquakes, Floods & weather, Conflict & war, Politics, Diplomacy,
  Protests, Economy & retail, Sport, Culture & parades, Cyber &
  technology, Environment & climate, Health & medicine, Humanitarian aid,
  Migration, Transport accidents, Obituaries (daftar + nomor cerita ada
  di komentar NUMBERS pada build.py; semua 42 cerita tercakup).
- Status OFFICIAL ditambahkan (scene 2 ITLOS, scene 12 FIA) + legenda
  status lengkap di footer (OFFICIAL = an authority's word).
- ALSO ON tetap format bersih v1 (teks + sumber, font 8–10px).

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
