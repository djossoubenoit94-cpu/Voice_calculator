"""Display helpers for the main calculator."""
import streamlit as st


def display_calculation(expression, result, previous=None):
    st.markdown('<div class="display-card">', unsafe_allow_html=True)
    st.markdown(f'<div class="expression">{expression or "Saisissez ou dictez une opération"}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="result">{result or "0"}</div>', unsafe_allow_html=True)
    if previous:
        st.caption(f"Calcul précédent : {previous}")
    st.markdown('</div>', unsafe_allow_html=True)
