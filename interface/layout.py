"""Calculation display with escaped user-provided text."""
from html import escape
import streamlit as st


def display_calculation(expression, result, previous=None):
    safe_expression = escape(str(expression)) if expression else "Saisissez ou dictez une opération"
    safe_result = escape(str(result)) if result not in (None, "") else "0"
    safe_previous = escape(str(previous)) if previous else "Prêt à calculer"
    st.markdown(
        '<section class="display-card" aria-label="Écran de calcul">'
        '<div class="display-label">Expression à vérifier</div>'
        f'<div class="display-expression">{safe_expression}</div>'
        f'<div class="display-result" aria-live="polite">{safe_result}<small> {escape("FCFA")}</small></div>'
        f'<div class="display-previous"><b>Dernier calcul / étapes :</b> {safe_previous}</div>'
        '</section>',
        unsafe_allow_html=True,
    )
