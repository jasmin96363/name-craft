import streamlit as st
from engine import generate_verified_names

st.set_page_config(page_title="Venture", page_icon="🏢")
st.title("Venture")

keywords = st.text_input("Keywords (e.g., wealth, fintech, growth)")
context = st.text_area("Context (e.g., modern finance brand, global appeal, starting letters)")
target_number = st.selectbox("Target Chaldean Number", [1, 2, 3, 4, 5, 6, 7, 8, 9], index=5)

if st.button("Generate Business Names"):
    if not keywords:
        st.warning("Please enter at least one keyword.")
    else:
        with st.spinner("Brainstorming and verifying business names..."):
            result = generate_verified_names("Business / Brand", keywords, context, target_number)
            st.markdown(result)
