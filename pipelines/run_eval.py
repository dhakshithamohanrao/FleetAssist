"""Run the test set and print the summary table.

  python pipelines/run_eval.py --name run1                 # main questions
  python pipelines/run_eval.py --name final --split all    # include the unseen holdout set
  python pipelines/run_eval.py --summarize data/eval/results/run_run1_....csv
                                                           # recompute after hand review
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402

from src.evaluation.run_eval import (load_questions, run_variants, write_run,  # noqa: E402
                                     write_summary)
from src.utils.helpers import load_config, set_seed  # noqa: E402
from src.utils.logger import get_logger  # noqa: E402

log = get_logger("run_eval")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--name", default="run")
    p.add_argument("--split", default="main", choices=["main", "holdout", "all"])
    p.add_argument("--summarize", help="recompute the summary of an existing run CSV")
    args = p.parse_args()

    if args.summarize:
        summary = write_summary(Path(args.summarize))
    else:
        cfg = load_config()
        set_seed(cfg["seed"])
        questions = load_questions(cfg, args.split)
        log.info("Running %d questions (%s split)", len(questions), args.split)
        df, rates = run_variants(questions, log.info)
        path, summary = write_run(df, rates, cfg, args.name)
        log.info("Results: %s", path)
    log.info("Summary: %s", summary)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(pd.read_csv(summary).to_string(index=False))


if __name__ == "__main__":
    main()
