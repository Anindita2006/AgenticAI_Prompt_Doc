
import streamlit as st
from levels import DOMAINS
from runner import run_prompt
from examiner import grade

st.set_page_config(layout="wide")
st.title("Prompt Doctor")

if "unlocked" not in st.session_state:
    st.session_state.unlocked = {}

col1, col2 = st.columns(2)

with col1:
    domain = st.selectbox("Domain", list(DOMAINS.keys()))
    levels = DOMAINS[domain]
    max_unlocked = st.session_state.unlocked.get(domain, 1)

    level_idx = st.selectbox("Level", range(1, max_unlocked+1), format_func=lambda i: f"L{i}: {levels[i-1]['name']}")
    if max_unlocked < 5:
        st.caption(f"🔒 Pass L{max_unlocked} to unlock L{max_unlocked+1}: {levels[max_unlocked]['name']}")
    lv = levels[level_idx-1]

    current_key = (domain, level_idx)
    if st.session_state.get("current_key") != current_key:
        st.session_state.current_key = current_key
        st.session_state.pop("output", None)
        st.session_state.pop("verdict", None)

    st.markdown(f"**Task:** {lv['task']}")
    st.markdown(f"**Sample:** `{lv['sample_input']}`")
    st.markdown("**Write your system prompt here** (instructions the AI follows to process the sample input above)")
    prompt = st.text_area("Your Prompt (system instructions)", height=200, placeholder="You are a support agent. Extract the issue and priority from the customer message...")
    if st.button("Submit"):
        with st.spinner("Running..."):
            out = run_prompt(prompt, lv["sample_input"])
            st.session_state.output = out
            verdict = grade(lv["level"], lv["principles"], lv["task"], prompt, lv["sample_input"], out)
            st.session_state.verdict = verdict
            if verdict.get("verdict") == "pass":
                st.session_state.unlocked[domain] = min(5, max(max_unlocked, level_idx + 1))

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