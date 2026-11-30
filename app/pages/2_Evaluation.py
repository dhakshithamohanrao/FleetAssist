"""Results page: latest scores, before/after table and every labelled answer."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from app.ui import footer  # noqa: E402
from src.evaluation.run_eval import read_run  # noqa: E402
from src.utils.helpers import load_config, resolve  # noqa: E402

st.set_page_config(page_title="Evaluation · FleetAssist", page_icon=":material/fact_check:",
                   layout="wide")
cfg = load_config()
results = resolve(cfg["paths"]["eval_results"])

st.title("Evaluation")
st.caption("Fixed test questions written from the documents before looking at any answer. "
           "Each answer is labelled correct, partly, wrong or refused_ok.")

runs = sorted(results.glob("run_*.csv"),                  # by time; in the same minute, final last
              key=lambda p: (p.stem[-13:], p.stem.startswith("run_final")))
order = [p.stem[4:-14] for p in runs]                                     # run names, oldest first
summaries = sorted(results.glob("summary_*.csv"),
                   key=lambda p: order.index(p.stem[8:]) if p.stem[8:] in order else 99)
if not summaries:
    st.info("No evaluation yet. Run `python pipelines/run_eval.py --name run1`.")
    footer()
    st.stop()

table = pd.concat([pd.read_csv(p) for p in summaries], ignore_index=True)
st.subheader("Before and after")
st.dataframe(
    table, hide_index=True, width="stretch",
    column_config={
        "top3_hit_rate": st.column_config.ProgressColumn("Top-3 hit rate", min_value=0, max_value=1, format="percent"),
        "share_correct": st.column_config.ProgressColumn("Correct", min_value=0, max_value=1, format="percent"),
        "share_correct_or_partly": st.column_config.ProgressColumn("Correct or partly", min_value=0, max_value=1, format="percent"),
        "source_accuracy": st.column_config.ProgressColumn("Source right", min_value=0, max_value=1, format="percent"),
        "keyword_match": st.column_config.NumberColumn("Keyword match", format="%.2f"),
        "refusals_right": "Out-of-scope refused",
        "wrong_refusals": "In-scope refused",
    })

st.subheader("Answers of one run")
run_path = st.selectbox("Run file", runs[::-1], format_func=lambda p: p.name)
df, meta = read_run(run_path)
st.caption(" · ".join(f"{k}: {v}" for k, v in meta.items()))
variant = st.segmented_control("Variant", list(df["variant"].unique()),
                               default=df["variant"].iloc[-1])
view = df[df["variant"] == variant]

left, right = st.columns([1, 2])
with left:
    misses = view[view["label"].isin(["partly", "wrong"])]
    counts = misses["failure_type"].value_counts().rename_axis("failure type").reset_index(name="misses")
    st.markdown("**Failure types**")
    st.dataframe(counts, hide_index=True, width="stretch")
    st.markdown("**Labels**")
    st.dataframe(view["label"].value_counts().rename_axis("label").reset_index(name="answers"),
                 hide_index=True, width="stretch")
with right:
    st.dataframe(view[["id", "question", "expected_doc", "cited_doc", "cited_section",
                       "best_score", "label", "failure_type", "review_note"]],
                 hide_index=True, width="stretch", height=420)
footer()
