"""Display helpers for the main calculator."""
from html import escape
import streamlit as st


def display_calculation(expression, result, previous=None):
    """Render the expression and result together as a large, accessible screen."""
    safe_expression = escape(str(expression)) if expression else "Saisissez ou dictez une opération"
    safe_result = escape(str(result)) if result not in (None, "") else "0"
    previous_html = (
        f'<div class="display-previous">Calcul précédent : {escape(str(previous))}</div>'
        if previous else '<div class="display-previous">Prêt à calculer</div>'
    )
    st.markdown(
        f'<section class="display-card" aria-label="Écran de la calculatrice">'
        f'<div class="display-label">Écran de calcul</div>'
        f'<div class="display-expression">{safe_expression}</div>'
        f'<div class="display-result" aria-live="polite">{safe_result}</div>'
        f'{previous_html}</section>',
        unsafe_allow_html=True,
    )
