# Gotchas — measured on cloud run `YvIscj0Dv3yU8OzG9` (build `0.1.1`) and a 6-date external parity audit

Two things had to go right before any of these numbers could be trusted, and both are worth quoting to
a customer, because astrology APIs are where silent wrong answers live.

## The verification actually caught a live bug: the Moon's apogee correction has a sign

The first build **added** the `uchaphon` (lunar-apogee) interpolation that the treatises **subtract**.
Consequence, measured at two separate instants:

- 1 December B.E. 2569 `24:00:00`: the Moon was `7°20′` off (`+440′`).
- 31 December B.E. 2569 `24:00:00`: the Moon was `9°38′` off (`+578′`).

Nothing errored. The Moon's **rasi, nakshatra, navamsa and house were simply wrong on every row** — which
is exactly the failure mode an astrology API can ship for years. Fixed as
`moon_true = (mean_moon - interp_uchaphon(...)) % circle`, anchored by
`test_moon_apogee_correction_sign_regression_vs_independent_instant`, and pinned for every 6 hours by
the portfolio canary, which asserts *exact* golden positions rather than sampling.

Lesson for any agent using this skill: when a chart disagrees with a printed almanac, suspect the
correction signs and the time standard before suspecting the almanac.

## Parity is asserted against two sources, not one

The in-repo reference table (1 Dec 2569 `24:00`, `จ.ศ. 1388`, `หรคุณ 507,210`) is a printed almanac, so it
was re-measured against an independent source: **`myhora.com`'s own server-computed positions**, read
straight out of the `chart-*.aspx?sN=rasi,degree,arcmin` URLs its per-day pages embed.

| Engine input (`clock_as_given`) | `จ.ศ.` | planets compared | mismatches |
|---|---|---|---|
| `2026-04-14T00:00:00` (Songkran, Chula Sakarat year boundary) | 1387 | 10 | 0 |
| `2026-04-16T00:00:00` (Songkran-day) | 1387 | 10 | 0 |
| `2024-03-01T00:00:00` (leap-day edge) | 1385 | 10 | 0 |
| `2019-01-02T00:00:00` (historical) | 1380 | 10 | 0 |
| `2026-12-02T00:00:00` (1 Dec 2569 24:00) | 1388 | 10 | 0 |
| `2027-01-01T00:00:00` (31 Dec 2569 24:00) | 1388 | 10 | 0 |

60 positions, 0 mismatches. Reproduce it yourself (no key, no install):
`python scripts/suriyayat_vs_myhora.py` in the showcase repo.

`myhora` day-pages state positions for the **end** of that day, i.e. the next calendar day at `00:00` in
`clock_as_given`. Getting that mapping backwards is the easiest way to "find" a bug that isn't there.

## `timeStandard` is not cosmetic

- `bangkok_utc_642` (default): naive strings are treated as `+07:00` Thailand time, then converted to
  the historical Bangkok meridian `UTC+06:42` — an 18-minute shift that printed almanacs are built on.
- `clock_as_given`: the wall clock you pass is used as-is.

Same input string, different positions, and both are "correct" for their own question. State which one
you used in any answer you give a user. `ephemeris_time_iso` in the row is the proof.

## A dropped or empty input silently becomes one `now` row

The default input is a single timestamp, so if your batch never arrives, `SUMMARY.requested_total` is
`1` and everything else looks healthy. Always reconcile: `requested_total` must equal the number of
timestamps you sent, and `charged_events` must equal `valid_charts`.

## Invalid timestamps are pushed and free

`bad-date` returns a row with `valid: false`, `planets: []`, every calendar field `null` and
`error: "invalid_timestamp:Invalid isoformat string: 'bad-date'"`, and it is **never charged**
(`SUMMARY.invalid_free`). Measured cloud run `YvIscj0Dv3yU8OzG9`:

- 11 timestamps -> `valid_charts: 10`, `charged_events: 10`, `invalid_free: 1`
- `chargedEventCounts`: `chart-computed: 10`, `apify-actor-start: 1`
- 0.8441 s of compute for the batch (~77 ms per chart), 3,355 ms end-to-end at 1024 MB

## Cost guardrails

- `chart-computed` is `$0.0015`, i.e. **`$1.50` per 1,000 charts**. `Actor.push_data(row)` runs **before**
  `Actor.charge(row)`, and only for rows with `valid: true`, so a billing failure can never cost someone
  data they paid for.
- The per-run `usageTotalUsd` accounts compute + storage (`apify-actor-start` is the one-time start
  event); **PPE event charges are not folded into that figure** — read `chargedEventCounts` for the
  product charge. Measured: the 11-timestamp run reported `usageTotalUsd ≈ 0.00045` while the product
  charge was 10 × `$0.0015`.
- There is no HTTP fetch anywhere in the Actor, so cost scales with charts, never with egress or
  page size. Batch up to 2,000 timestamps in one run instead of starting 2,000 runs.

## This is not modern astronomy (and must not be sold as such)

The Suriyayat Moon is not the modern sidereal Moon: at 2027-01-01 00:00 the classical value here is
`กันย์ (5) 25°35′`, while a modern sidereal computation puts the Moon near `127°`. Both are "right" for
their own question — the treatise and the published Thai almanacs arbitrate this skill's numbers, and
`references/actor-index.md` lists where to go for modern ephemeris data.
