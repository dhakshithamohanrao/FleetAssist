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
