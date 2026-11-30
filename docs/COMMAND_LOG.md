# Command log

Every command used to build FleetAssist, phase by phase, with what it printed.
Run from the project root (`K:\Dhakshitha\FleetAssist` on the build PC) with the venv.

## Phase 1 - Setup
```powershell
git clone https://github.com/dhakshithamohanrao/FleetAssist.git
cd FleetAssist
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements.txt     # ~5 min, downloads PyTorch (CPU)
.venv\Scripts\python -m pip freeze > requirements-lock.txt
code .
```
Result: Python 3.12.10, streamlit 1.67.0, torch 2.15.0+cpu, sentence-transformers 6.3.0, anthropic 2.14.0.

## Phase 2 - Knowledge base
No commands: nine documents written by hand in `data/knowledge_base/`, glossary in `config/glossary.yaml`.

## Phase 3 - Index
```powershell
.venv\Scripts\python pipelines\build_index.py
.venv\Scripts\python -m pytest -q tests\test_chunker.py
```
Result: 9 documents, 77 chunks, 51 words per chunk on average, vectors 384 wide, 49.7 s on first run.
Chunker tests: 5 passed.

## Phase 4 - Retrieval and answers
```powershell
.venv\Scripts\python -m pytest -q
```
Result: 19 passed. Manual check of 12 questions: see `NOTES.md`.

## Phase 5 - Chat app
```powershell
.venv\Scripts\streamlit run app\Home.py --server.port 8601
```
Result: chat answers with sources; out-of-scope "Einkommensteuer" refused; thumbs click wrote one row to `data/feedback.csv`.

## Phase 6 - Evaluation run 1
```powershell
.venv\Scripts\python pipelines\run_eval.py --name run1
.venv\Scripts\python pipelines\run_eval.py --summarize data\eval\results\run_run1_20261130_1851.csv   # after hand review
```
Result: see `data/eval/results/summary_run1.csv` and NOTES.md (Phase 6).
