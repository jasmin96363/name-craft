import streamlit as st
from engine import generate_verified_names

st.set_page_config(page_title="First Name", page_icon="👤")
st.title("First Name")

keywords = st.text_input("Keywords (e.g., wisdom, light, strength)")
context = st.text_area("Context (e.g., modern, easy to pronounce, starting letters)")
country = st.text_input("Country / Cultural Origin (e.g., India, Japan, UK)")
target_number = st.selectbox("Target Chaldean Number", [1, 2, 3, 4, 5, 6, 7, 8, 9], index=5)

if st.button("Generate Personal Names"):
    if not keywords:
        st.warning("Please enter at least one keyword.")
    else:
        with st.spinner("Brainstorming and verifying personal names..."):
            result = generate_verified_names(
                "Personal / Baby Name",
                keywords,
                context,
                target_number,
                country if country else "Global"
            )
            st.markdown(result)
