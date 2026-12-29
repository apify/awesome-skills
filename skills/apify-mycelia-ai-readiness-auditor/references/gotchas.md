# Gotchas — measured on a 25-domain cloud run (build `0.1.2`, run `9ETY21Vr5Tb8x2nIN`)

Corpus: 10 AI-forward dev platforms, 13 mainstream SaaS/e-commerce domains, 2 unreachable `.invalid`
controls. Result: 23 reachable, `charged_events == reachable == 23`, 22 of 23 reachable domains have a
valid `llms.txt` (20 at root, 2 only on `docs.`).

## `Accept: text/markdown` in a homepage probe is a lie — and this Actor fixed it

The first version asked the homepage with
`Accept: text/html,text/plain,text/markdown,application/json;q=0.9,*/*;q=0.8`. Items without an explicit
`q` all default to **q=1.0**, so `text/markdown` competed equally with `text/html` and
`cloudflare.com`, `linear.app` and `resend.com` answered the homepage with their **agent-facing Markdown
variant**. Every HTML signal came back empty (`title: null`, `meta_description: null`, `jsonld: []`) and
the Actor confidently emitted `complete_title_and_meta_description` for sites that already do it.
`cloudflare.com` scored 92 that way and 100 after the probe was corrected. Take-away for any agent:
if you ask for two content types in one header you get whichever the server likes, and you must not
then claim the page "has no title".

## A root `404` on `llms.txt` is not "this brand publishes nothing for agents"

Measured from the same egress: `anthropic.com/llms.txt` → 404 while `docs.anthropic.com/llms.txt` → 200
(112 KB, `text/plain`); `langchain.com` → 404 while `python.langchain.com/llms.txt` → 200;
`stripe.com` → 404 while `docs.stripe.com/llms.txt` → 200. So the Actor probes `docs.<domain>` after a
root miss and reports `llms_txt_scope: "docs_subdomain"` plus the fix `publish_llms_txt_at_root`.
Credit is given, but never silently — a report can always see where the file actually lives.

## `llms_txt_bytes` is a floor, not a size

Bodies are read to 350 KB. `mailchimp.com/llms.txt` really is 526,839 B; the row says 349,999 and
`llms_txt_truncated: true`. The same applies to `llms_full_txt_truncated` (measured truncated:
`stripe.com`, `supabase.com`, `hubspot.com`). Never present a truncated number as the size, and never
compare two sites byte-to-byte when one is truncated.

## Redirects are followed, and the redirect target is what gets audited

`gymshark.com` → `us.checkout.gymshark.com` (a Shopify market page) with no `<title>` at all, so the
row's `title: null` and `complete_title_and_meta_description` are *true of the page an agent got*.
`final_url` is the tell: read it before telling a customer their metadata is missing, and before
concluding a brand does not publish `llms.txt` (the market subdomain had one).

## `thin_spa_shell` was a silent false negative until a test forced it

The mount detector originally matched hard-coded strings (`id="root"`, `id="__next"`) in **double
quotes only**, so `id='__next'` and `id=app` — both valid HTML5 — never matched. Detection is now a
quote-tolerant, exact-token regex (`detect_spa_mount`), and `<div id="app-root-view">` /
`<div data-id="root">` / `<a href='/id=root'>` must not match. If you roll your own detector, pin the
negatives too.

## The AI-search vs AI-training split is the most useful row in the corpus

`figma.com` blocks `GPTBot`, `ClaudeBot`, `Google-Extended` and `CCBot` **while allowing**
`OAI-SearchBot`, `PerplexityBot`, `Claude-SearchBot` and `Applebot-Extended` — i.e. it accepts being
cited and refuses being trained. Read `ai_search_bots_allowed` and `ai_training_bots_allowed`
separately; a single "AI allowed: yes" number destroys the finding. 23/23 reachable domains allow the
search bots, 22/23 allow training bots.

## `has_sitemap_xml` is mostly true because robots.txt says so

The flag is `robots.txt Sitemap:` lines **or** a `<urlset>`/`<sitemapindex>` at `/sitemap.xml`. In this
corpus all 23 reachable domains reported true — that is not a bug, it is what big sites publish. Do not
report it as a differentiator.

## Billing semantics worth quoting to a customer

- `Actor.push_data(row)` runs **before** `Actor.charge(...)`; a billing failure can never cost someone
  data they paid for.
- Unreachable / DNS-failed / timed-out domains are written to the dataset and never charged
  (`unreachable_free` in `SUMMARY`). The 2 `.invalid` controls cost $0.
- $0.002 per reachable domain → $2.00 per 1,000. Apify margin 20%.

## Latency is egress-dependent

Cloud per-domain: min 351 ms, median 1,017 ms, p90 1,762 ms, max 2,501 ms (the max is `hubspot.com`);
whole 25-domain run 9.3 s. A local run from Thailand on the same corpus was several times slower — do
not quote local latency.
