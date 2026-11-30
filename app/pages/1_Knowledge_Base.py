"""Document browser: every source the chatbot may answer from, as written."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from app.ui import footer  # noqa: E402
from src.ingestion.load_documents import load_documents  # noqa: E402
from src.utils.helpers import load_config, resolve  # noqa: E402

st.set_page_config(page_title="Knowledge base · FleetAssist", page_icon=":material/menu_book:")
cfg = load_config()
docs = load_documents(resolve(cfg["paths"]["knowledge_base"]))

st.title("Knowledge base")
st.caption(f"{len(docs)} process documents for the fictional Werk Nordhafen. "
           "These are the only texts FleetAssist answers from.")

labels = {f"{d['doc_id']} · {d['title']}": d for d in docs}
names = list(labels)
wanted = st.query_params.get("doc", "")              # direct link: ?doc=FA-09
start = next((i for i, n in enumerate(names) if n.startswith(wanted)), 0) if wanted else 0
doc = labels[st.selectbox("Document", names, index=start)]

with st.container(horizontal=True):
    st.badge(f"Owner: {doc['owner_role']}", icon=":material/person:", color="blue")
    st.badge(f"Version {doc['version']}", icon=":material/history:", color="gray")
    st.badge(f"Reviewed {doc['last_reviewed']}", icon=":material/event:", color="gray")

diagram = resolve("data/diagrams") / f"{doc['doc_id']}.png"
if diagram.exists():
    text_col, chart_col = st.columns([3, 2], gap="large")
    with chart_col:
        st.markdown(f"**Flowchart {doc['doc_id']}**")
        st.image(str(diagram))
else:
    text_col = st.container()
with text_col:
    st.markdown(doc["body"])
footer()
