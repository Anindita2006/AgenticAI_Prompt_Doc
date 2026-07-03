
import streamlit as st
from levels import DOMAINS
from runner import run_prompt
from examiner import grade

st.set_page_config(layout="wide")
st.title("Prompt Doctor")

col1, col2 = st.columns(2)

with col1:
    domain = st.selectbox("Domain", list(DOMAINS.keys()))
    levels = DOMAINS[domain]
    level_idx = st.selectbox("Level", range(1,6), format_func=lambda i: f"L{i}: {levels[i-1]['name']}")
    lv = levels[level_idx-1]
    st.markdown(f"**Task:** {lv['task']}")
    st.markdown(f"**Sample:** `{lv['sample_input']}`")
    st.markdown("**Write your system prompt here** (instructions the AI follows to process the sample input above)")
    prompt = st.text_area("Your Prompt (system instructions)", height=200, placeholder="You are a support agent. Extract the issue and priority from the customer message...")
    if st.button("Submit"):
        with st.spinner("Running..."):
            out = run_prompt(prompt, lv["sample_input"])
            st.session_state.output = out
            st.session_state.verdict = grade(lv["level"], lv["principles"], lv["task"], prompt, lv["sample_input"], out)

with col2:
    if "output" in st.session_state:
        st.markdown("**Live Output**")
        st.code(st.session_state.output)
    if "verdict" in st.session_state:
        v = st.session_state.verdict
        for p in v.get("principles", []):
            icon = "✅" if p["pass"] else "❌"
            st.markdown(f"{icon} **{p['name']}**")
            if not p["pass"]:
                st.markdown(f"*Weakness:* {p['weakness']}")
                st.markdown(f"*Q:* {p['question']}")
        st.markdown(f"**Verdict:** {'✅ PASS' if v['verdict']=='pass' else '🔄 REVISE'}")