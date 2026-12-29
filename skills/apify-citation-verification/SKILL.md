---
name: apify-citation-verification
description: Check a reference list for fake, mismatched or retracted papers before anyone sees it, then format the verified ones. Routes "are these citations real", "check my references for hallucinated papers", "find retracted papers in this bibliography", "verify these DOIs", "format these references in APA / MLA / Chicago / Harvard / IEEE / Vancouver", "turn these DOIs into BibTeX" and "find real papers on <topic> instead of making them up" to Actors that look each reference up in Crossref, OpenAlex, PubMed and Retraction Watch data and return OK / CHECK / FIX per reference with the matched DOI and the differences. Use when an agent or a person has a list of citations (often AI-written) and needs proof they exist and are cited correctly, or needs a formatted bibliography from identifiers. Pay per reference; no API key besides Apify; no scraping of Google Scholar.
author: Panda Federation (pandadad0214) — routes to Actors built by the author; no affiliate or referral parameters
author_url: https://github.com/pandadad0214
metadata:
  category: data-extraction
  keywords: "citations, references, citation-checker, fake-citations, hallucinated-references, retractions, retraction-watch, doi, crossref, openalex, pubmed, bibliography, apa, mla, chicago, harvard, ieee, vancouver, bibtex, ris, literature-search, google-scholar-alternative, research, apify"
---

# Citation verification and formatting

Turn "are these references real?" into a per-reference verdict an agent can act on: each citation, DOI or title is matched against Crossref and OpenAlex (PubMed for biomedical IDs), checked for retractions, corrections and expressions of concern, and returned as OK (verified), CHECK (found, but details differ or a notice exists) or FIX (not found, miscited, a DOI that belongs to another paper, or retracted). Verified items can be formatted in six styles plus BibTeX and RIS in the same flow.

Disclosure: the author of this skill owns the Actors it routes to (`pandadad0214/*`). They are pay-per-result Actors on the Apify Store; no referral or tracking parameters are used anywhere in this skill.

## Example prompts

Prompts this skill handles:

- "Here are the 14 references from my draft. Which ones are fake, wrong or retracted?"
- "Verify these DOIs and give me the verified ones in APA 7 and BibTeX."
- "Find 10 real, recent papers on retrieval-augmented generation in clinical settings, with DOIs and open-access links."

Out of scope (the boundary):

- "Write my literature review / do my assignment for me." The skill verifies and formats sources; it does not write coursework. Plagiarism or AI-text detection is also out of scope.

## Prerequisites

- Apify account ([sign up](https://apify.com))
- Authentication via one of:
  - `apify login` (OAuth, if using the Apify CLI)
  - `APIFY_TOKEN` environment variable
  - Token from [Apify Console → Settings → Integrations](https://console.apify.com/settings/integrations)

## Workflow

1. Decide the job: verify (Reference Checker), format only (Citation Formatter), or find real papers first (Literature Search). For biomedical evidence tables, use PubMed Evidence Table.
2. Build the input from the user's list: Reference Checker takes `dois`, `titles` or a pasted `bibliography`; Citation Formatter takes `references` (one per item) and `styles`. Fetch the input schema first if unsure.
3. Tell the user the estimated cost ceiling before large runs (see [Cost](#cost)). Set the input limit for the Actor, and through the Apify API or Apify MCP set `maxTotalChargeUsd` on the run. The Apify CLI has no spend-cap flag.
4. Report the counts from each Reference Checker row's `status` (OK / CHECK / FIX), list every FIX with the reason, and link the dataset. Read `verdict`, `status`, `summary` and `integrity`. Never present a FIX reference as verified.

## When to use this vs apify-research-papers

- Use this skill when the user already has references and wants to know whether they are real, match the cited details, or have been retracted, or when they want a formatted bibliography (APA, MLA, Chicago and other styles, BibTeX, RIS) or a PubMed evidence table.
- Use [apify-research-papers](https://github.com/apify/awesome-skills/blob/main/skills/apify-research-papers/SKILL.md) to discover literature on a topic: most-cited papers, arXiv preprints, papers by an author, or whether the research shows a consensus, combining OpenAlex, Crossref, arXiv and PubMed.
- The two can be combined: find papers with apify-research-papers, then check the finished reference list here before it is shared or submitted.

## Actor routing

| User need | Actor ID | Tier | Best for |
|-----------|----------|------|----------|
| Check references for fake, mismatched or retracted papers | `pandadad0214/reference-checker` | community | Reference lists, AI-written drafts, peer review |
| Format DOIs / ISBNs / PMIDs / arXiv IDs / messy references | `pandadad0214/citation-formatter` | community | APA, MLA, Chicago, Harvard, IEEE, Vancouver, BibTeX, RIS |
| Find real papers on a topic (Google Scholar alternative) | `pandadad0214/literature-search` | community | Ranked papers with DOIs, citation counts, free PDF links, retraction flags |
| PubMed search to evidence table with PRISMA counts | `pandadad0214/pubmed-evidence-table` | community | Systematic reviews, medical writing |
| Same tools as an MCP server for agents | `pandadad0214/panda-research-mcp` | community | Claude, Cursor or any MCP client |

`Tier` = `apify` (Apify-maintained, prefer) or `community` (third-party).

## Calling Actors

### Option A: Apify CLI

Reference Checker, to verify a DOI and a full reference and return formatted citations for the ones that pass:

```bash
apify actors call "pandadad0214/reference-checker" \
  -i '{"dois": ["10.1038/nature14539"], "bibliography": "Smith J. A made-up paper title. Nature. 2021;600:1-2."}' \
  --json \
  --user-agent apify-awesome-skills/apify-citation-verification \
  2>/dev/null
```

Citation Formatter, when only formatted citations are needed. Read the top-level `apa`, `mla` and other requested style fields, plus `bibtex` and `ris`:

```bash
apify actors call "pandadad0214/citation-formatter" \
  -i '{"references":["10.1038/nature14539","arXiv:1706.03762"],"styles":["apa","mla"],"includeBibtex":true}' \
  --json \
  --user-agent apify-awesome-skills/apify-citation-verification \
  2>/dev/null
```

Literature Search, to find real papers on a topic. Read `status`, `title`, `authors`, `year`, `doi`, `pdfUrl` and `retracted`; here `citations` is the citation count:

```bash
apify actors call "pandadad0214/literature-search" \
  -i '{"query":"retrieval augmented generation clinical","yearFrom":2023,"maxResults":10,"retractedPapers":"exclude"}' \
  --json \
  --user-agent apify-awesome-skills/apify-citation-verification \
  2>/dev/null
```

PubMed Evidence Table, for biomedical articles. Read `status`, `pmid`, `title`, `studyDesign`, `sampleSize` and `retractionStatus`:

```bash
apify actors call "pandadad0214/pubmed-evidence-table" \
  -i '{"queries":["semaglutide[tiab] AND obesity[tiab]"],"maxResults":10}' \
  --json \
  --user-agent apify-awesome-skills/apify-citation-verification \
  2>/dev/null
```

Panda Research MCP, as a single Actor run (always pass your own references; an empty input runs a built-in example). Read each row's `status`; rows also carry `tool`, `index` and `doi`:

```bash
apify actors call "pandadad0214/panda-research-mcp" \
  -i '{"tool":"check_references","references":["10.1038/nature14539","Smith J. A made-up paper title. Nature. 2021;600:1-2."]}' \
  --json \
  --user-agent apify-awesome-skills/apify-citation-verification \
  2>/dev/null
```

### Fetch the rows

Each call above ends by printing JSON for the run. Wait until the run has finished. Take `storage.defaultDatasetId` from the output (`defaultDatasetId` on CLI versions before 1.6.3) and replace `DATASET_ID`:

```bash
apify datasets get-items DATASET_ID --format json \
  --user-agent apify-awesome-skills/apify-citation-verification 2>/dev/null
```

Use `--limit` and `--offset` to page through large datasets. Fetching dataset items does not start a new Actor run.

### Option B: Apify MCP server

Add `https://mcp.apify.com?actors=pandadad0214/reference-checker,pandadad0214/citation-formatter,pandadad0214/literature-search` to the client, or call `call-actor` with the Actor IDs above and the same input JSON. Read the rows with `get-dataset-items`.

## Output fields

Reference Checker writes one dataset row per reference. The result of the check is in `status`: `OK`, `CHECK` or `FIX`.

| Field | Meaning |
|-------|---------|
| `status` | The result to act on. `OK` = verified (check `integrity.status` too, which can be `unknown`). `CHECK` = found, but read the warnings or notices. `FIX` = not found, miscited, or retracted; do not cite as written. |
| `input` | The reference, DOI or title exactly as submitted. Use it to match the row to the user's list (`index` gives the order). |
| `verdict` | Headline result. `retracted` takes priority over a title mismatch or any other metadata result; the paper must not be cited as supporting evidence. Other values include `verified`, `title-mismatch`, `expression-of-concern`, `uncertain` and `not-found`. |
| `safeToCite` | `true` only when the citation matched, the retraction check completed, and no retraction or other blocking issue was found. Otherwise `false`. |
| `metadataVerdict` | How the supplied citation matched the record, kept separately from the headline verdict. A retracted paper with the wrong title has `verdict: "retracted"` and `metadataVerdict: "title-mismatch"`. |
| `summary` | One-line description that starts with the status, for example `OK: verified; DOI 10.1038/nature12373 | ...` or `FIX: retracted; ...`. |
| `matchedDoi` | DOI of the matching paper, or `null` when no match was found. |
| `integrity` | Retraction and notice information: `integrity.status`, `integrity.isRetracted`, `integrity.hasExpressionOfConcern`, `integrity.hasCorrection` and `integrity.notices[]`. `isRetracted` can be `null` and `integrity.status` can be `unknown` when no retraction data was checked. |
| `integrity.notices[]` | One object per notice with `type`, `label`, `noticeDoi`, `date` and `source` (for example `retraction-watch` or `publisher`). The same notice can appear once per source. The list can be empty even for a retracted paper if only OpenAlex or the title showed the retraction. |
| `citations.apa` | Ready-to-paste APA citation made from the matched record. |
| `citations.bibtex` | BibTeX entry for the matched record. Other requested styles are under `citations` too (`mla`, `chicago`, `harvard`, `ieee`, `vancouver`, `ris`). |
| `mismatches`, `warnings`, `doiResolvesTo`, `error` | Details behind a CHECK or FIX: mismatched fields, warnings, the paper a cited DOI actually belongs to, and any lookup error. |

`citations` is `null` when the reference was not formatted, such as a FIX reference or one with no confirmed DOI; `citationNote` says why. Choose formats with `citationFormats` (default APA, MLA and BibTeX). For a `CHECK` row, read the warnings and notices before citing.

**A retracted paper returns `verdict: "retracted"`.** This takes priority even when the supplied title also differs. The same row has `safeToCite: false`, `status: "FIX"` and `integrity.isRetracted: true`; `metadataVerdict` still records how the citation matched. An expression of concern changes an otherwise verified result to `verdict: "expression-of-concern"`. Also read `status`, `summary` and `integrity` for details. If `error` is set, report that reference as not checked rather than as verified.

## Cost

Prices in USD, read from each Actor's Apify Store pricing on 2026-12-29. All five Actors are pay per event. Paid Apify plans get lower prices; check the linked Actor pages for current prices before a large run.

| Actor | Event | Free | Bronze | Silver | Gold, Platinum, Diamond |
|-------|------|------|--------|--------|-------------------------|
| [pandadad0214/reference-checker](https://apify.com/pandadad0214/reference-checker) | `reference-checked`, per reference checked, including not-found ones | $0.01 | $0.009 | $0.008 | $0.007 |
| [pandadad0214/citation-formatter](https://apify.com/pandadad0214/citation-formatter) | `citation-formatted`, per citation found and formatted | $0.003 | $0.0027 | $0.0024 | $0.0021 |
| [pandadad0214/literature-search](https://apify.com/pandadad0214/literature-search) | `paper-found`, per paper returned | $0.003 | $0.0027 | $0.0024 | $0.0021 |
| [pandadad0214/literature-search](https://apify.com/pandadad0214/literature-search) | `expert-found`, per expert returned in experts mode only | $0.0025 | $0.00225 | $0.002 | $0.00175 |
| [pandadad0214/pubmed-evidence-table](https://apify.com/pandadad0214/pubmed-evidence-table) | `article-found`, per PubMed article returned | $0.004 | $0.0036 | $0.0032 | $0.0028 |
| [pandadad0214/panda-research-mcp](https://apify.com/pandadad0214/panda-research-mcp) | `reference-tool-call`, per successful `check_references` or `format_citations` call (up to 10 references) | $0.01 | $0.009 | $0.008 | $0.007 |
| [pandadad0214/panda-research-mcp](https://apify.com/pandadad0214/panda-research-mcp) | `search-tool-call`, per successful `search_literature` or `pubmed_evidence_table` call that returns results (up to 20 papers) | $0.02 | $0.018 | $0.016 | $0.014 |

Every Actor also charges `apify-actor-start`: **$0.00005** per start event, with one event per GB of memory and a minimum of one event per run. This applies even if a run returns no results.

Worked example at free-plan prices:

- Check 40 references in one Reference Checker run: 40 × $0.01 = $0.40, plus $0.00005 start fee = **about $0.40**. The APA and BibTeX citations from that same run are included.
- Find 10 papers, format 5 other citations and build a 5-article PubMed table in three separate runs: (10 × $0.003) + (5 × $0.003) + (5 × $0.004) = $0.03 + $0.015 + $0.02 = $0.065, plus 3 × $0.00005 = $0.00015, for **$0.06515**.

Ways to keep costs down:

- If you need both verification and formatted citations, set `citationFormats` on Reference Checker instead of running Citation Formatter afterwards.
- Batch references into one run.
- Always set a limit: `maxReferences` for Reference Checker and Citation Formatter (default 1,000), `maxResults` for Literature Search (default 100) and PubMed Evidence Table (default 200). Always pass the user's own input, because an empty Reference Checker, PubMed Evidence Table or Panda Research MCP input falls back to example data.
- Set `retractedPapers: "exclude"` (Literature Search) or `retractedArticles: "exclude"` (PubMed Evidence Table) to drop retracted items without being charged for them. By default they are returned, flagged and charged.
- Panda Research MCP charges per tool call, not per item. At free-plan prices, checking 2 to 10 references in one `check_references` call costs $0.01 plus the start fee, compared with $0.01 per reference plus the start fee on Reference Checker.

## Gotchas

- A DOI that resolves to a different paper than the citation describes comes back as CHECK or FIX with the differences listed; show the user the mismatch instead of "fixing" it silently.
- Retracted papers are FIX even though they exist. Say so plainly.
- "Not found" means not found in Crossref or OpenAlex, not proof of fabrication: books, grey literature, very new papers and some non-English works can be missing. Tell the user to review not-found items rather than calling them fake.
- Titles with no DOI match on similarity; lower `minMatchScore` (Actor) or `min_match_score` (MCP) only if the user accepts looser matches.
- Reference Checker charges per reference checked, including not-found ones (that verdict is the product). Citation Formatter and Literature Search charge only for resolved items.
