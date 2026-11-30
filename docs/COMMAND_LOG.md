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

## Phase 7 - Improvement round
```powershell
.venv\Scripts\python pipelines\run_eval.py --name run2           # after the two-passage fix
npx @mermaid-js/mermaid-cli -i data\diagrams\FA-09.mmd -o data\diagrams\FA-09.png -b white -w 900 -s 2   # same for FA-04, FA-06
.venv\Scripts\python pipelines\build_index.py                    # after adding CL-01, CL-02, AA-01
.venv\Scripts\python pipelines\run_eval.py --name run3
.venv\Scripts\python pipelines\build_index.py                    # after merging short sections
.venv\Scripts\python pipelines\run_eval.py --name run4
.venv\Scripts\python pipelines\run_eval.py --name final --split all   # threshold 0.41 + holdout
```
Results: `data/eval/results/summary_run1..4.csv`, `summary_final.csv`; table in NOTES.md (Phase 7).

## Replay everything yourself
```powershell
.\scripts\run_all.ps1          # index, tests, evaluation (local_check, not committed), then the app
```
Or in VS Code: Ctrl+Shift+P -> "Tasks: Run Task" -> "FleetAssist: run everything".

## Phase 8 - Documentation
```powershell
.venv\Scripts\python -m pytest -q                 # 24 passed
.venv\Scripts\streamlit run app\Home.py --server.port 8601
# screenshots taken with headless Chrome into docs\screenshots\
```

## Run 5 - steps first
```powershell
.venv\Scripts\python -m pytest -q                                  # 34 passed
.venv\Scripts\python pipelines\run_eval.py --name run5 --split all
```
Result: correct 47% -> 53%, correct or partly 50% -> 57%; see NOTES.md (Run 5).

## Run 6 - Gemini language-model mode
```powershell
(Get-Content .env) -replace '^ANTHROPIC_API_KEY=', 'GEMINI_API_KEY=' | Set-Content .env -Encoding ascii   # run by the user
python scripts/check_key.py                                      # ACCEPTED (free check)
.venv\Scripts\python pipelines\run_eval.py --name run6_gemini --split all   # ~7 min, 36 Gemini calls
```
Result: Gemini 57% correct, 70% correct or partly, 86% source right, 6/6 off-topic refused; see NOTES.md (Run 6).
