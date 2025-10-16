import streamlit as st
from medsense import Chatbot
from medsense.utils import short_id

st.set_page_config(page_title="MedSense Pro", page_icon="🩺", layout="centered")
st.title("🩺 MedSense Pro — Medical Information & Triage Chatbot")
st.caption("Educational only • Not medical advice • If this is an emergency, call your local emergency number")

@st.cache_resource
def load_bot():
    return Chatbot()

bot = load_bot()

if "history" not in st.session_state:
    st.session_state.history = []
if "session_id" not in st.session_state:
    st.session_state.session_id = short_id("sess")

with st.sidebar:
    st.header("Knowledge & Settings")
    st.write("Add PDFs/TXT/HTML to the `knowledge/` folder and run `python ingest.py` to refresh the index.")
    st.markdown("- Current retriever set in `config.yaml` (tfidf/bm25/sbert).")
    if st.button("Clear chat"):
        st.session_state.history = []
        st.rerun()

    st.markdown("---")
    st.write("**Optional inputs**")
    age_group = st.selectbox("Age group", ["", "Adult", "Child", "Older adult"], index=0)
    severity = st.slider("Symptom severity (0–10)", 0, 10, 3)
    duration_days = st.number_input("Duration (days)", min_value=0, max_value=60, value=2, step=1)

prompt = st.text_input("Describe your question or symptoms:", placeholder="e.g., Burning after spicy meals")

col1, col2 = st.columns([1,1])
ask_clicked = col1.button("➤ Ask")
if ask_clicked and prompt.strip():
    with st.spinner("Thinking..."):
        resp = bot.answer(prompt.strip(), severity=severity, duration_days=duration_days, age_group=age_group or None)
        st.session_state.history.append(("user", prompt.strip()))
        st.session_state.history.append(("assistant", resp["text"]))
        st.session_state.last_resp = resp

for role, msg in st.session_state.history:
    st.chat_message("user" if role=="user" else "assistant").write(msg)

if "last_resp" in st.session_state:
    resp = st.session_state.last_resp
    with st.expander("Citations & triage details"):
        st.markdown("**Citations used:**")
        for c in resp["citations"]:
            st.write(f"- {c}")
        st.markdown("**Triage:**")
        st.json(resp["triage"])
