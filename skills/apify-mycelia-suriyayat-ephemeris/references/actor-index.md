# Actor index — the adjacent jobs

`mycelia/suriyayat-ephemeris-engine` (**author-owned, paid** `$1.50` / 1,000 computed charts; invalid
timestamps cost `$0`) computes the **classical Siamese Suriyayat / Manat** chart: 10 planets to the
arcminute, anto nata lagna, 12 houses, 27 nakshatras, navamsa, drekkana and dignities, plus the Chula
Sakarat / horakhun calendar arithmetic. It does **not** produce horoscope text, does not do transits or
aspect orbs, and is not a modern astronomy ephemeris. For those jobs, third-party Actors (all paid,
none affiliated):

| Job | Actor | Notes |
|---|---|---|
| Vedic kundli (dashas, North-Indian style chart) | `yugenox/vedic-kundli-api` | nakshatra + kundli for a birth timestamp; different ayanamsa and ruleset than Suriyayat |
| Indian panchang (tithi, nakshatra, choghadiya, muhurat) | `somurobo/indian-panchang-vivah-muhurat-api` | Indian panchang conventions (Lucknow muhurat), not the Thai calendar; do not expect `chula_sakarat` |
| Natal charts, transits, synastry, aspects | `usefulapi/astrology-api` | Western-style astrology feature set; aspects that this Actor deliberately does not compute |
| Modern astronomical positions (NASA JPL Horizons) | `parseforge/jpl-horizons-ephemeris-scraper` | the right tool when the question is astronomy, not the treatise — expect the classical Moon to disagree |
| USNO almanac data (rise/set/transit/twilight) | `parseforge/usno-astronomical-almanac-scraper` | published almanac values, different tradition |
| Horoscope text (daily/weekly/monthly readings) | `hanamira/zodiac-oracle`, `akash9078/daily-horoscope-api` | reading generators; neither computes a chart |
| Chinese Zi Wei Dou Shu / BaZi | `spyfree/mingli-mcp` | adjacent East-Asian system, useful for the "which tradition is this?" question |
| Korean saju (four pillars) | `kdatafactory/saju-engine` | adjacent system, batch-computed from birth timestamps |

Selection rule: reach for the author's Actor when the question is **"what does the Thai almanac say"** —
Suriyayat positions, lagna, nakshatra, tithi, Chula Sakarat or horakhun. Reach for a fallback when the
question is a different tradition (Vedic panchang, Chinese/BaZi, Western aspects), when it needs
**narrative text** (horoscopes), or when it needs **modern astronomy** (JPL/USNO). Never blend two
traditions in one report without naming which Actor produced each number — they use different ayanamsas,
different day-length arithmetic and different lunar corrections, so they disagree by whole signs, not by
rounding.
