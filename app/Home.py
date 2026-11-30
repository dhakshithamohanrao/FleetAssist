"""FleetAssist chat page.  Run from the project root:  streamlit run app/Home.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from app.ui import DISCLAIMER, footer  # noqa: E402
from src.generation.answerer import answer, load_resources  # noqa: E402
from src.generation.llm_client import has_api_key  # noqa: E402
from src.utils.feedback import log_feedback  # noqa: E402
from src.utils.helpers import resolve  # noqa: E402

st.set_page_config(page_title="FleetAssist", page_icon=":material/directions_car:")

EXAMPLES = [
    "Was mache ich, wenn sich der Schlüsselkasten nicht öffnen lässt?",
    "How do I book a pool car?",
    "Ich hatte einen Unfall, was muss ich tun?",
]


@st.cache_resource(show_spinner="Loading the search index and embedding model...")
def resources():
    return load_resources()


try:
    res = resources()
except FileNotFoundError:
    st.error("No search index yet. Build it once from the project root:\n\n"
             "`python pipelines/build_index.py`", icon=":material/error:")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------- sidebar ----------
with st.sidebar:
    st.subheader("FleetAssist")
    key = has_api_key(res.cfg["generation"])
    use_llm = st.toggle("Language model answers", value=key, disabled=not key,
                        help="Off: show the best matching document passage (no API key needed).")
    if not key:
        st.caption(":material/key_off: No API key in `.env` (GEMINI_API_KEY), so answers are the best matching "
                   "passage (retrieval-only mode).")
    st.markdown("**Try an example**")
    for q in EXAMPLES:
        if st.button(q, width="stretch"):
            st.session_state.pending = q
    if st.button("Clear chat", icon=":material/delete:", type="tertiary"):
        st.session_state.messages = []
        st.rerun()
    st.info(DISCLAIMER, icon=":material/info:")

mode = "llm" if use_llm else "retrieval_only"

st.title("FleetAssist")
st.caption("Ask a fleet question in German or English. Answers come only from the approved "
           "process documents, with their source. If nothing matches, FleetAssist says so.")


def save_rating(i: int) -> None:
    m = st.session_state.messages[i]
    value = st.session_state[f"fb_{i}"]
    if value is None:
        return
    src = "; ".join(f"{s['doc_id']} {s['section']}" for s in m["sources"]) or "-"
    log_feedback(resolve(res.cfg["paths"]["feedback"]), m["question"], m["content"], src,
                 m["mode"], "up" if value == 1 else "down")
    st.toast("Thanks, your rating was saved.", icon=":material/check:")


def show_assistant(i: int, m: dict) -> None:
    if m.get("notice"):
        st.caption(f":material/info: {m['notice']}")
    st.markdown(m["content"])
    if m["sources"]:
        with st.expander("Sources"):
            for s in m["sources"]:
                st.markdown(f"- **{s['title']}** ({s['doc_id']}), section *{s['section']}*, "
                            f"version {s['version']} · similarity {s['score']:.2f}")
    label = "language model" if m["mode"] == "llm" else "retrieval-only"
    st.caption(f"Mode: {label} · best similarity {m['best_score']:.2f}")
    st.feedback("thumbs", key=f"fb_{i}", on_change=save_rating, args=(i,))


for i, m in enumerate(st.session_state.messages):
    with st.chat_message(m["role"]):
        if m["role"] == "assistant":
            show_assistant(i, m)
        else:
            st.markdown(m["content"])

question = st.chat_input("Ask a fleet question") or st.session_state.pop("pending", None)
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.spinner("Searching the documents..."):
        r = answer(question, mode=mode, res=res)
    st.session_state.messages.append({
        "role": "assistant", "content": r["answer"], "sources": r["sources"], "mode": r["mode"],
        "best_score": r["best_score"], "refused": r["refused"], "notice": r["notice"],
        "question": question})
    st.rerun()

if not st.session_state.messages:
    st.info("Type your question in the box **at the bottom of the page** "
            "(\"Ask a fleet question\") and press Enter, or pick an example in the sidebar.",
            icon=":material/arrow_downward:")

footer()
