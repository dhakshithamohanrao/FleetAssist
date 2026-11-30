"""Small pieces shared by every page."""
import streamlit as st

DISCLAIMER = "Prototype with fictional data, not real company information."


def footer() -> None:
    st.divider()
    st.caption(f":material/info: {DISCLAIMER} FleetAssist answers from invented documents "
               "for the fictional plant Werk Nordhafen; they are not real fleet rules.")
