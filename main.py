import streamlit as st
import subprocess

st.set_page_config(page_title="My Projects", page_icon="📊", layout="centered")

st.title("📂 Summary Projects")
st.write("Click below to open the project you want:")

col1, col2 = st.columns(2)

with col1:
    if st.button("🏦 Bank Summary", use_container_width=True):
        subprocess.Popen(
            r"D:\SUMMARY\Distinct\bank_money_transfer.bat", shell=True)
        st.success("✅ Bank Summary started! Check the new window.")

with col2:
    if st.button("📑 Account Summary", use_container_width=True):
        subprocess.Popen(
            r"D:\SUMMARY\Account_Count\Distinct1\summary.bat", shell=True)
        st.success("✅ Account Summary started! Check the new window.")
