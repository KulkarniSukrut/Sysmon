import streamlit as st
from ensemble_detection import predict_text  # Only import ONE function

st.set_page_config(page_title="AI Threat Detector", layout="centered")

st.markdown("""
# 🛡️ AI-Powered Threat Detection
Enter any command line, PowerShell command, or Sysmon event text and let the model classify if it's safe or malicious.
""")

user_input = st.text_area("Enter command or log:", height=180)

if st.button("Analyze 🚀"):
    if user_input.strip() == "":
        st.warning("⚠️ Please enter something first.")
    else:
        result = predict_text(user_input)

        st.subheader("🔍 AI Results")
        st.json(result)

st.markdown("---")
st.caption("Made by Sukrut — Future Google Engineer 💪🔥")
