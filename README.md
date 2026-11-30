# FleetAssist

**A fleet-support chatbot that answers only from approved process documents, shows its source,
says "I do not know" when it is unsure, and is scored on a fixed set of test questions.**

Python · Streamlit · sentence-transformers · scikit-learn · Anthropic API (optional) · pytest

> **Data honesty.** FleetAssist is a learning and portfolio project on a **fictional** plant,
> "Werk Nordhafen". Every document, role, code and system name (FleetBook, KeyBox-Terminal,
> DocArchive, CostTrack) is invented. Nothing is taken from, or describes, any real company's
> processes or systems. There is no personal data in the repository.

![Key box question answered with its sources](docs/screenshots/1_key_box_answer.png)

## The problem
Fleet users ask the same practical questions again and again ("the key box will not open",
"how do I book a pool car", "what do I do after an accident"), and the answers are spread across
emails, PDFs and colleagues. A chatbot only helps if the process knowledge behind it is written
down clearly and the bot is tested, because a bot that confidently invents a step is worse than
no bot.

## What it does
| Capability | What the user gets |
|---|---|
| Answers from approved sources | Steps built only from retrieved document text |
| Source display | Document title, section and version under every answer |
| Safe refusal | "I do not know this. Please contact fleet management." when nothing matches well |
| German and English | Questions in either language, with typos and short wording (glossary expansion) |
| Process documents | 9 process documents in one template, 2 checklists, 1 work instruction, 3 flowcharts |
| Scored evaluation | 36 test questions, 5 scored runs, a before/after table and an honest failure list |
| Feedback log | Thumbs up / down per answer, saved to `data/feedback.csv` |
| Two answer modes | Language model (needs a key) or retrieval-only (free, no key) |

| Out-of-scope question refused | Knowledge base with flowchart |
|---|---|
| ![Refusal](docs/screenshots/2_refusal.png) | ![Knowledge base](docs/screenshots/3_knowledge_base.png) |

## Architecture
Two flows meet in `data/index/`. The offline flow builds the index from the documents; the
online flow answers each question from it. The test runner calls the same `answer()` function
as the app, so the scores describe what users actually get.

```mermaid
flowchart LR
    subgraph offline["Offline: python pipelines/build_index.py"]
        D[data/knowledge_base/*.md<br/>12 documents] --> L[1 Load<br/>header + body]
        L --> C[2 Chunk<br/>one chunk per ## section]
        C --> E[3 Embed<br/>multilingual MiniLM]
        E --> I[(4 Index<br/>chunks.json + embeddings.npy)]
    end
    subgraph online["Online: answer(question)"]
        Q[Question<br/>DE or EN] --> G[5 Retrieve<br/>glossary expansion + cosine top 4]
        I --> G
        G --> T{6 Guard<br/>best score >= 0.41?}
        T -- no --> R[Refusal message]
        T -- yes --> M{7 Generate}
        M -- API key --> LLM[Claude with strict rules]
        M -- no key --> QB[Quote best passages]
        LLM --> S[8 Cite title, section, version]
        QB --> S
    end
    S --> APP[Streamlit chat app]
    S --> EV[9 Evaluate: pipelines/run_eval.py]
```

| Layer | Responsibility | Lives in |
|---|---|---|
| Streamlit UI | Chat, sources, feedback, document browser, results page | `app/` |
| Answer layer | Input check, refusal guard, prompt, model call, source list | `src/generation/` |
| Retrieval layer | Glossary expansion, embedding search, TF-IDF keyword baseline | `src/retrieval/` |
| Ingestion | Load documents, split into chunks | `src/ingestion/` |
| Knowledge base | Process documents, glossary, flowcharts | `data/knowledge_base/`, `config/glossary.yaml`, `data/diagrams/` |
| Evaluation | Test questions, scoring, results files | `src/evaluation/`, `data/eval/` |

## Quick start (Windows, step by step)
You need **Python 3.10 - 3.12** (not 3.13+; PyTorch wheels lag behind) and Git.

```powershell
# 1. Get the code
git clone https://github.com/dhakshithamohanrao/FleetAssist.git
cd FleetAssist

# 2. Create and activate a virtual environment
py -3.12 -m venv .venv
.venv\Scripts\activate

# 3. Install the packages (first time ~5 minutes: PyTorch CPU is large)
python -m pip install --upgrade pip
pip install -r requirements.txt
#    exact versions used to build the project: pip install -r requirements-lock.txt

# 4. Build the search index (first run downloads the embedding model, ~50 s)
python pipelines/build_index.py

# 5. Run the tests
pytest -q

# 6. Start the chat app, then open http://localhost:8501
streamlit run app/Home.py
```

Optional: reproduce the scores with `python pipelines/run_eval.py --name check --split all`.
One command does steps 4-6 plus the evaluation: `.\scripts\run_all.ps1`.
In VS Code: Ctrl+Shift+P → **Tasks: Run Task** → **FleetAssist: run everything**.

macOS / Linux: use `python3.12 -m venv .venv` and `source .venv/bin/activate`; the rest is the same.

### Optional: language-model answers
Copy `.env.example` to `.env` and put your own Anthropic API key after `ANTHROPIC_API_KEY=`.
`.env` is git-ignored; never commit it. With a key, the sidebar switch "Language model answers"
turns on and answers are written by `claude-opus-5-5` from the retrieved passages under strict
rules (answer only from the context, refuse otherwise, cite the source). Without a key, the app
quotes the best matching passages (retrieval-only mode). All results below are retrieval-only,
because the project was built and scored without a key.

### Troubleshooting
| Problem | Fix |
|---|---|
| `No search index yet` in the app | Run `python pipelines/build_index.py` from the project root |
| `pip` fails on torch | Check `python --version`; use Python 3.10 - 3.12 |
| `requirements.txt` not found | You are not in the `FleetAssist` folder: `cd FleetAssist` |
| `streamlit` not recognised | Activate the venv first: `.venv\Scripts\activate` |
| Scripts are blocked in PowerShell | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` |
| A symlink warning while downloading the model | Harmless on Windows; the model is copied instead |

## Results
Fixed test set: `data/eval/questions.csv` (31 main questions: 21 German, 10 English, 26 in scope,
5 out of scope, 6 with typos or very short wording, 5 multi-step; plus 5 holdout questions kept
unseen until the final run). Expected document and facts were written **before** looking at any
answer. Each answer was labelled `correct`, `partly`, `wrong` or `refused_ok` (a strict rule
first, then reviewed by hand; notes in the `review_note` column of each run CSV).

![Evaluation page](docs/screenshots/4_evaluation.png)

**Before and after** (embedding search, retrieval-only mode):

| Run | Change | Correct | Correct or partly | Source right | Out-of-scope refused | In-scope refused |
|---|---|---|---|---|---|---|
| run1 | first version | 35% | 46% | 76% | 1/5 | 1/26 |
| run2 | quote the best two passages of the best document | 46% | 54% | 76% | 1/5 | 1/26 |
| run3 | added 2 checklists + 1 work instruction | 42% | 46% | 68% | 1/5 | 1/26 |
| run4 | merged their too-short sections | 50% | 54% | 72% | 1/5 | 1/26 |
| final | threshold 0.35 → 0.41, 36 questions incl. holdout | 47% | 50% | 72% | 3/6 | 1/30 |
| **run5** | **steps first: "how do I…" questions show the *Ablauf* (steps) section of the best document first** | **53%** | **57%** | 72% | 3/6 | 1/30 |

**Embedding search vs. keyword baseline (TF-IDF)**, run 5: top-3 hit rate 93% vs 93% (a tie;
in run 4 TF-IDF was even ahead, 96% vs 92%), correct answers 53% vs 23%. So embedding search does
**not** find the right document more often on this small corpus, but it picks more useful
passages and more than doubles the share of correct answers. It stays the default.

**Biggest failure group: retrieval of the right section (12 of 17 misses in run 5, down from 14).**
The right document is almost always found, but the quoted passage can be a neighbouring section.
Run 5 fixed this for "how do I…" questions (for "how do i book a pool car" the answer now shows the
booking steps instead of the scope paragraph); fact questions ("how long are damage files kept")
still miss. **Second: the refusal threshold.**
In-scope questions score 0.42-0.75, out-of-scope 0.26-0.63, so no single threshold separates them;
"Kfz-Steuer for a new car" (0.63) is still answered. **Holdout:** 2 of 4 held-back in-scope
questions are correct in run 5 (1 of 4 in the final run). They were seen once in the final run,
so they are no longer fully unseen; the steps-first rule was written without looking at them.

Against the blueprint targets: answer quality 57% correct-or-partly (target 80%, **not met**),
source accuracy 72% (target 85%, **not met**), safe refusal 3/6 (target 4/5, **not met**),
reliability (empty / long / unknown input give a message, not a crash: **met**),
reproducibility (one command each for index and scores: **met**). These are retrieval-only
numbers; the language-model mode is designed to close the section and refusal gaps and is the
next thing to score.

Full run history and reasoning: [NOTES.md](NOTES.md). Every command used: [docs/COMMAND_LOG.md](docs/COMMAND_LOG.md).

## Knowledge base
| ID | Document | Owner role | Fictional system |
|---|---|---|---|
| FA-01 | Führerscheinkontrolle und Dokumentation | Fleet administration | FleetBook |
| FA-02 | Hochzeitsfahrzeuge: Reservierung bis Rücknahme | Fleet coordination | FleetBook |
| FA-03 | Dienstfahrzeuge: Reservierung und Buchung | Fleet administration | FleetBook |
| FA-04 | Fahrzeugausgabe und Fahrzeugrücknahme (+ flowchart) | Fleet coordination | KeyBox-Terminal |
| FA-05 | Fahrzeugzustand prüfen und dokumentieren | Fleet coordination | FleetBook |
| FA-06 | Schäden bearbeiten und Folgeprozesse (+ flowchart) | Fleet administration | FleetBook, CostTrack |
| FA-07 | Abrechnung von Dienstfahrzeugen und Nutzung | Fleet controlling | CostTrack |
| FA-08 | Dokumentenablage: Fahrzeug- und Vorgangsdokumente | Fleet administration | DocArchive |
| FA-09 | Störung: Schlüsselkasten lässt sich nicht öffnen (+ flowchart) | Fleet coordination | KeyBox-Terminal |
| CL-01 / CL-02 | Checklists: vehicle handover / return with condition check | Fleet coordination | FleetBook |
| AA-01 | Work instruction: damage report with form SB-01 | Fleet administration | FleetBook |

Every document uses the same template (`data/knowledge_base/_template.md`): purpose, scope, roles,
steps, required papers, interfaces and systems, common problems, escalation. Synonyms such as
Schlüsselschrank / key box / KeyBox live in `config/glossary.yaml`.

## Project structure
```
FleetAssist/
├── app/                    Home.py (chat), pages/1_Knowledge_Base.py, pages/2_Evaluation.py, ui.py
├── config/                 config.yaml (all settings), glossary.yaml (synonyms)
├── data/
│   ├── knowledge_base/     12 documents (.md) + template
│   ├── diagrams/           FA-04, FA-06, FA-09 flowcharts (.mmd + .png)
│   ├── eval/               questions.csv, results/ (run CSVs + summaries)
│   └── index/              chunks.json, embeddings.npy (built, git-ignored)
├── src/
│   ├── ingestion/          load_documents.py, chunker.py
│   ├── retrieval/          embedder.py, index_store.py, retriever.py, keyword_baseline.py
│   ├── generation/         prompt.py, llm_client.py, answerer.py
│   ├── evaluation/         metrics.py, run_eval.py
│   └── utils/              helpers.py, logger.py, feedback.py
├── pipelines/              build_index.py, run_eval.py
├── scripts/run_all.ps1     index, tests, evaluation and app in one go
├── notebooks/              01_question_analysis.md (the 20 likely user questions)
├── tests/                  chunker, retriever, answerer, metrics, feedback (34 tests)
├── docs/                   screenshots/, COMMAND_LOG.md
├── NOTES.md                phase-by-phase log, run history, decisions
├── requirements.txt        packages; requirements-lock.txt = exact versions
└── .env.example            ANTHROPIC_API_KEY= (copy to .env, never commit .env)
```

## Limitations and next steps
- **Small, self-written corpus, tuned on its own questions.** Scores may not carry over; the
  holdout set already shows that.
- **Section retrieval is still the weak spot for fact questions.** Next: score the language-model mode (it sees all four
  passages), add a cross-encoder re-ranker, or index each step list together with its purpose.
- **Refusal by similarity alone cannot separate fleet-sounding off-topic questions.** Next: a topic
  check or the language model's own refusal rule.
- **Labels were reviewed by one person** (the author), with the risk of self-grading bias; the
  expected answers were fixed before any bot output to limit it.
- Real use would need the true fleet documents written together with the fleet team, access
  control, and monitoring of the feedback log.

## License
No license file yet: all rights reserved by the author until one is added.
