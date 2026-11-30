# FleetAssist work notes

A running log of what was done in each phase, what surprised us and what we decided.

## Phase 1 - Setup (2026-11-30)
- Python 3.12 venv in `.venv`, packages from `requirements.txt` (exact versions in
  `requirements-lock.txt`). Torch installs as the CPU build; nothing needs a GPU.
- Language model: Anthropic API, `claude-opus-5-5`, effort `low`. The key lives only in `.env`
  (git-ignored). Without a key the app runs in retrieval-only mode.

## Phase 2 - Knowledge base
- Nine documents FA-01 ... FA-09 in one template, all invented ("Werk Nordhafen",
  FleetBook, KeyBox-Terminal, DocArchive, CostTrack). 17 glossary groups.
- The 20-question analysis is in `notebooks/01_question_analysis.md`.

## Phase 3 - Ingestion
- 9 documents -> 77 chunks, 51 words on average, longest 190 words. Index build takes ~50 s
  on the first run (model download), a few seconds afterwards.
- Note: the embedding model reads at most 128 word pieces, so the end of the longest
  "Ablauf" chunks is not embedded. Candidate fix for Phase 7 if retrieval misses steps.

## Phase 4 - Manual check of 12 questions (retrieval-only)
| Question | Best score | Top source | OK? |
|---|---|---|---|
| Schlüsselkasten öffnet nicht | 0.73 | FA-09 Häufige Probleme | yes (doc), section could be Ablauf |
| how do i book a pool car | 0.50 | FA-03 Buchungsregeln | doc yes, Ablauf would be better |
| schluesselkasten klemmt (typo-ish) | 0.69 | FA-09 | yes |
| Rückgabe (one word) | 0.68 | FA-04 | yes |
| Unfall, was tun? | 0.47 | FA-06 Erforderliche Unterlagen | doc yes, section weak |
| km cost estate car (English) | 0.63 | FA-07 Kostensätze | yes |
| Führerschein wie oft | 0.68 | FA-01 Ablauf | yes |
| Hochzeitsauto | 0.59 | FA-02 | yes |
| Kfz-Steuer Neuwagen (out of scope) | 0.63 | FA-07 | **no - answered, should refuse** |
| company holidays (out of scope) | 0.27 | - | refused, correct |
| Wetter morgen (out of scope) | 0.25 | - | refused, correct |
| empty input | - | - | input message, correct |

Surprises:
- The right **document** is found every time, but the best **section** for "what do I do"
  questions is often "Häufige Probleme" instead of "Ablauf".
- An out-of-scope question that shares fleet words (Kfz-Steuer, Neuwagen) scores as high as
  real questions. A single similarity threshold may not separate them; Phase 6 will measure it.

## Phase 6 - Test set and run 1
- 31 main questions (21 German, 10 English; 26 in scope, 5 out of scope; 6 with typos or very
  short wording; 5 multi-step) plus 5 unseen holdout questions kept for the final run.
  Expected document and facts were written from the documents before any answer was seen.
- Labels: a strict rule gives the first label (right cited document + share of expected facts),
  then every embedding answer was reviewed by hand. Changed: Q10 failure type -> document,
  Q22 wrong -> partly. Notes are in the `review_note` column of the run CSV.
- No API key on the build PC, so run 1 compares keyword baseline and embedding retrieval-only.

| Variant | Top-3 hit | Correct | Correct or partly | Source right | OOS refused | In-scope refused |
|---|---|---|---|---|---|---|
| keyword baseline (TF-IDF) | 0.92 | 0.15 | 0.27 | 0.77 | 0/5 | 0/26 |
| embedding, retrieval-only | 0.92 | 0.35 | 0.46 | 0.76 | 1/5 | 1/26 |

What failed most and why (21 misses): **retrieval, 15** - the right document is almost always
found (top-3 hit 0.92) but the single quoted passage is a neighbouring section ("Buchungsregeln",
"Erforderliche Unterlagen") instead of the one with the facts. **Threshold, 5** - out-of-scope
questions that share fleet words (Kfz-Steuer, Betriebsferien, company cars at another plant)
score 0.40-0.63, as high as real questions; one typo question (Q25) scored 0.24 and was refused.
**Document, 1** - "every 6 months" sits in Geltungsbereich instead of in the steps.
Fix first: the retrieval group - show more of the best document, not one passage.
Embedding search does **not** beat TF-IDF on the top-3 hit rate (tie at 0.92); it wins on
answer quality because it picks better passages.

## Phase 7 - Improvement round, diagrams, checklists
Same 31 main questions in every run; the questions were never changed. Every embedding answer
was reviewed by hand in each run (see `review_note`).

| Run | What changed | Correct | Correct or partly | Source right | OOS refused | In-scope refused |
|---|---|---|---|---|---|---|
| run1 | baseline (one passage, threshold 0.35) | 0.35 | 0.46 | 0.76 | 1/5 | 1/26 |
| run2 | **fix:** quote the best two passages of the best document | 0.46 | 0.54 | 0.76 | 1/5 | 1/26 |
| run3 | added CL-01, CL-02, AA-01 (check that nothing broke) | 0.42 | 0.46 | 0.68 | 1/5 | 1/26 |
| run4 | merged the too-short sections of CL-01/CL-02/AA-01 | 0.50 | 0.54 | 0.72 | 1/5 | 1/26 |
| final | threshold 0.35 -> 0.41, plus 5 unseen holdout questions (36 total) | 0.47 | 0.50 | 0.72 | 3/6 | 1/30 |

- **Fixed:** the biggest group (retrieval, 15 misses in run 1). Showing two passages of the best
  document lifted correct answers from 35% to 46%.
- **Something broke and was fixed:** the new checklists had 35-word "Zweck" sections that won the
  search for "what do I check before driving" and "accident" questions but held no facts (run 3).
  Merging them into the checklist sections (design rule: 80-250 words) fixed it (run 4).
- **Threshold:** in-scope best scores are 0.42-0.75 (one typo question at 0.24); out-of-scope are
  0.26-0.63. They overlap, so no threshold separates them. 0.41 refuses one more out-of-scope
  question at no cost; Kfz-Steuer (0.63), Betriebsferien (0.46) and "company cars at another
  plant" (0.51) are still answered. This needs the language-model mode (it is told to refuse) or
  a topic check, not a better number.
- **Still fails:** retrieval of the right *section* (14 misses), e.g. the booking steps for
  "how do i book a pool car" come from "Buchungsregeln". **Holdout (unseen) questions:** 1 of 4
  in-scope correct, 1 of 1 out-of-scope refused - the gains do not fully carry over, as the
  blueprint warned for a small corpus tuned on its own questions.
- Flowcharts: `data/diagrams/FA-04`, `FA-06`, `FA-09` (.mmd + .png), linked from the documents and
  shown on the Knowledge Base page. PNGs exported with `@mermaid-js/mermaid-cli`.
- Embedding vs keyword: top-3 hit rate is a tie (0.93 vs 0.93 in the final run), so embedding
  search does **not** beat TF-IDF on finding the document. It does give twice the correct answers
  (0.47 vs 0.23) because it picks more useful passages, so it stays the default.

## Phase 8 - Documentation and fresh-clone test
- README: problem, screenshots, architecture (Mermaid, renders on GitHub), step-by-step quick
  start, troubleshooting, before/after results, honest target check, limitations.
- `pytest -q`: 24 passed. Pipeline code logs through `src/utils/logger.py` (console +
  `logs/fleetassist.log`, git-ignored); the API key is never printed or logged.
- Fresh clone test (2026-11-30): cloned from GitHub into an empty folder, new Python 3.12 venv,
  `pip install -r requirements.txt`, `python pipelines/build_index.py` (12 documents, 85 chunks),
  `pytest -q` (24 passed), and a key-box question answered from FA-09 in retrieval-only mode.
- Repository check: no `.env`, no index files, no feedback file, no logs tracked.

## Run 5 - steps first (2026-11-30)
Problem seen in the live app: "How do I book a pool car?" answered with the *Geltungsbereich*
(scope) of FA-03 instead of its *Ablauf* (booking steps). The search finds the right document but
ranks the scope paragraph higher, because it shares more words with the question.

Fix (`src/retrieval/retriever.py`, `retrieval.steps_first: true`): if the question asks for a
procedure ("wie buche ich", "was mache/muss ich", "was nun", "how do I", "what now", ...), put the
best *Ablauf* section of the best document first; the passage the search liked best follows it,
so nothing is lost. Fact questions ("wie oft", "wie lange", "was kostet") are left alone.
The patterns were written from the question style, not from the holdout rows.

| Run | Correct | Correct or partly | Keyword match | Holdout correct | Section misses |
|---|---|---|---|---|---|
| final | 47% | 50% | 0.47 | 1/4 | 14 |
| run5 | 53% | 57% | 0.55 | 2/4 | 12 |

Fixed: Q02 (book a pool car) and H04 (name a scanned document). No answer got worse.
Still wrong: Q18 (parking fees: the wrong *document* is found, so the rule cannot help), fact
questions whose fact sits in another section (Q10, Q21), and the threshold group.
Tests: 34 passed (new: which questions count as "how do I", and the pool-car answer shows the steps).

## Run 6 - language-model mode with Gemini (2026-11-30)
- The available key was a Google AI Studio (Gemini) key, so `src/generation/llm_client.py` got a
  second provider (REST API, key in `GEMINI_API_KEY`, `generation.provider: gemini`). Anthropic
  stays available. `scripts/check_key.py` checks either key for free without printing it.
- Model choice: `gemini-3.5-flash-lite` answered English questions in German at first; after an
  explicit language rule it translated, but invented the code `CC-NNNN` for `KS-NNNN`. Switched to
  `gemini-3.5-flash`, which keeps names and codes. Prompt now says: answer in the question's
  language, keep system names, button labels, form codes and numbers as written.
- 36 questions, 7 s apart (free quota), ~7 minutes, about 36 requests. Every Gemini answer was
  read and labelled by hand (the keyword rule undercounts translated English answers).

| Variant | Correct | Correct or partly | Source right | OOS refused | In-scope refused |
|---|---|---|---|---|---|
| keyword baseline | 23% | 30% | 73% | 0/6 | 0/30 |
| retrieval-only (run 5 rules) | 53% | 57% | 72% | 3/6 | 1/30 |
| **Gemini** | **57%** | **70%** | **86%** | **6/6** | 9/30 |

- Targets now met: source accuracy (86% vs 85%), safe refusal (6/6), no invented steps.
  Not met: answer quality 70% vs 80%.
- Gemini misses: 11 retrieval (7 refusals because the right passage was not in the four given,
  4 partly), 1 document (Q10), 1 threshold (Q25 typo, never reaches the model).
- Next: more passages for the model (top 8), then rerun.
