import streamlit as st
import os

st.set_page_config(page_title="Unified Groww • IBKR • eToro • Gold/Silver Terminal", page_icon="📊", layout="wide")

APP_PASSWORD = os.environ.get("DASHBOARD_PIN", "2026")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.markdown("### 🔒 Private Trading Command Center")
    pwd = st.text_input("Enter Access PIN / Password:", type="password")
    if st.button("Unlock Terminal"):
        if pwd == APP_PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Incorrect PIN / Password")
    st.stop()

with st.sidebar:
    st.title("🌐 Master Switcher")
    app_choice = st.radio(
        "Choose Live Terminal:",
        ["🥇🥈 Live Gold & Silver (Spot Terminal)", "📈 Groww • IBKR • eToro (Stock Screener)"],
        index=0
    )
    if st.button("🔒 Lock Terminal", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()
    st.divider()

target_file = "gold_dashboard.py" if "Gold & Silver" in app_choice else "app.py"
with open(target_file, "r", encoding="utf-8") as f:
    code = f.read()

code = code.replace("st.set_page_config(", "# st.set_page_config(")
exec(compile(code, target_file, "exec"), {"__name__": "__main__"})
