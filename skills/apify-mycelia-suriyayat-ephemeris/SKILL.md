---
name: apify-mycelia-suriyayat-ephemeris
description: Compute classical Siamese Suriyayat (สุริยยาตร์) and Manat planetary positions instead of guessing them: all 10 classical planets (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu, Uranus/Mertayu) to the arcminute, the anto nata lagna ascendant and its 12 houses, 27 nakshatras, navamsa, drekkana and moolatrikon/singal/samasa/neecha dignities, plus Chula Sakarat, Buddhist era, horakhun, masaken, avoman, suratin and tithi. Use when asked for a Thai/Siamese astrology chart, where an LLM or a Western library returns the wrong rasi, whether a Thai almanac date is right, what a Suriyayat position for a birth or election moment is, which nakshatra or tithi a timestamp falls in, to convert a Gregorian date to Chula Sakarat/horakhun, or to batch-compute charts for many timestamps. Deterministic arithmetic, no browser, no scraping; verified against published Thai ephemerides to the arcminute.
author: Mycelia
author_url: https://apify.com/mycelia
metadata:
  category: data-extraction
  keywords: Thai astrology, Suriyayat, Suriyayatra, สุริยยาตร์, Manat, ephemeris, lagna, anto nata, nakshatra, navamsa, drekkana, rasi, Chula Sakarat, horakhun, tithi, planetary dignity, Siamese calendar, Vedic kundli alternative, birth chart API
---

# Where a Western library gives you the wrong rasi: run the classical Suriyayat computation

Thai and Siamese astrology does not use the Western tropical zodiac and does not use the Indian
Lahiri ayanamsa. This skill answers chart questions with the **classical Suriyayat and Manat treatise
arithmetic** (`คัมภีร์พระสุริยยาตร์` / `พระมานัตต์`) — the same arithmetic published Thai almanacs use —
and returns it as JSON: 10 planets to the arcminute, the ascendant, houses, nakshatras, divisional
charts and dignities. Everything is deterministic arithmetic, so the same input always returns the
same chart and there is nothing to re-scrape or re-render.

Disclosure: the primary Actor here (`mycelia/suriyayat-ephemeris-engine`) is built and maintained by
the author of this skill and is paid, pay-per-event (`$1.50` per 1,000 computed charts; invalid
timestamps are returned and cost `$0`). The fallbacks in `references/actor-index.md` are third-party
and paid too. Links have no referral parameters.

## Example prompts

Prompts this skill handles:

- "What is the Suriyayat Moon position for 14 May 2026, 09:30 in Bangkok?"
- "Give me the lagna (ascendant) and the 12-house placement for this birth timestamp."
- "Which nakshatra and tithi does this timestamp fall in?"
- "Convert 12 April 2026 to Chula Sakarat / horakhun / Buddhist era."
- "Why does my Python ephemeris library say the Moon is in a different rasi than the Thai almanac?"
- "Here are 400 election times; give me a chart for each."

Out of scope (the boundary): this is the **classical treatise** system, so it is not the tool for
modern tropical/astrological software aspects (transit orbs, aspects tables), not a horoscope-text
generator, and not NASA ephemeris data for astronomy. For those, see `references/actor-index.md`.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)
- Nothing else: no browser, no proxy, no external ephemeris library. Compute cost is ~77 ms per chart
  (11 charts in 0.84 s of compute, measured in cloud run `YvIscj0Dv3yU8OzG9`).

## Workflow

1. **Decide which time standard the question implies** — this is the single highest-risk decision in
   this skill. `timeStandard: "bangkok_utc_642"` (the default) converts civil timestamps to the
   historical Bangkok meridian `UTC+06:42`, which is what printed Thai almanacs are published in.
   `timeStandard: "clock_as_given"` treats the wall clock as-is, with no meridian shift. Same input
   string, different positions. If you are reproducing a printed almanac, use the default; if you are
   reproducing a chart you computed elsewhere from a local timestamp, say which one you used.
2. Write the input: `timestamps` (ISO-8601, or the literal `now`, up to 2,000 per run),
   `latitude` / `longitude` (default Bangkok `13.7563, 100.5018`; used for the lagna), and
   `adjustLocalLongitude` (default `true`).
3. Run it:

```bash
apify actors call mycelia/suriyayat-ephemeris-engine \
  --input '{"timestamps":["2026-05-14T09:30:00"],"timeStandard":"clock_as_given"}' \
  --json \
  --user-agent apify-awesome-skills/apify-mycelia-suriyayat-ephemeris \
  2>/dev/null
```

4. Read the **KV summary** alongside the dataset — it reconciles billing in one line:

```bash
apify api GET "key-value-stores/<defaultKeyValueStoreId>/records/SUMMARY" \
  --user-agent apify-awesome-skills/apify-mycelia-suriyayat-ephemeris 2>/dev/null
```

   `SUMMARY.charged_events == SUMMARY.valid_charts`, with `invalid_free` counting the timestamps that
   were pushed but not charged. Measured run `YvIscj0Dv3yU8OzG9`: 11 timestamps ->
   `valid_charts: 10`, `charged_events: 10`, `invalid_free: 1`, and `bad-date` cost `$0`.
5. Pull rows when you need per-chart detail:

```bash
apify datasets get-items <defaultDatasetId> --format json \
  --user-agent apify-awesome-skills/apify-mycelia-suriyayat-ephemeris 2>/dev/null
```

Full input schema (token-free):
`GET https://api.apify.com/v2/acts/mycelia~suriyayat-ephemeris-engine/builds/default`

Published one-click Task pages (append `.md` for the machine-readable rendition) — use these when the
question is narrow rather than a full chart:

- 10-planet ephemeris calculator — <https://apify.com/mycelia/suriyayat-ephemeris-engine/examples/suriyayat-thai-planetary-ephemeris-calculator>
- lagna + 27 nakshatra API — <https://apify.com/mycelia/suriyayat-ephemeris-engine/examples/thai-astrology-lagna-and-27-nakshatra-api>
- Chula Sakarat / horakhun calendar converter — <https://apify.com/mycelia/suriyayat-ephemeris-engine/examples/chula-sakarat-horakhun-lunar-calendar-converter>

## Key output fields

42 fields per row; `planets[]` carries 10 entries.

| Field | Use |
|---|---|
| `planets[].rasi_index` / `rasi_th` / `rasi_en` / `degree` / `arcmin` / `total_arcmin` / `formatted` | the position, to the arcminute — this is the answer most questions want |
| `planets[].nakshatra_index` / `nakshatra_th` / `nakshatra_group_th` | which of the 27 nakshatras, and its group |
| `planets[].dignity` / `dignity_th` | `moolatrikon` (own sign) / `singal` (exalted) / `samasa` (neutral) / `neecha` (fallen) |
| `planets[].navamsa` / `drekkana` | D9 and D3 divisional charts |
| `planets[].house_from_lagna` | bhava 1-12 from the ascendant |
| `lagna_rasi_th` / `lagna_degree` / `lagna_arcmin` / `lagna_navamsa` / `lagna_nakshatra_th` / `lagna_roek_group_th` | the anto nata ascendant (and its `lagna_formatted`) |
| `chula_sakarat` / `buddhist_era` / `horakhun` / `suratin` / `kammajaphon` / `masaken` / `avoman` | the calendar arithmetic the treatises run on |
| `tithi` / `lunar_phase_th` | lunar day and its Thai name (e.g. `แรม 7 ค่ำ`) |
| `vara` / `vara_th` | weekday number and Thai name |
| `uchaphon` / `manat_power` | the lunar-apogee interpolation and the Manat strength value behind the corrections |
| `ephemeris_time_iso` | the instant actually computed — **read this to prove which time standard was used** |
| `valid` / `error` | whether the row is a chart or an unparseable timestamp |

## Do not

- Do not report a position without saying which `timeStandard` produced it; the same string gives
   different rasi under the two modes.
- Do not present these numbers as modern astronomy. This is the traditional system: at the same
   instant the classical Moon differs from a modern sidereal computation, and only the treatise (and
   published Thai almanacs) arbitrate it.
- Do not "fix" a disagreement with a Western library by editing the engine — check the time standard
   first, then the apogee correction (`uchaphon` is interpolated and **subtracted**).
- Do not use it for transit tables or horoscope text — it computes positions and calendar values only.

## References

- `references/gotchas.md` — the measured parity audit (6 dates against myhora.com, 0 mismatches), the
  apogee sign bug this verification caught, and the cost/billing semantics.
- `references/actor-index.md` — third-party Actors for the adjacent jobs (Vedic kundli, panchang,
  modern ephemeris, horoscope text).
