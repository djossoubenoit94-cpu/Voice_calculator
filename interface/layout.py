"""Large reference-style display for VoiceCalc AI."""
from html import escape
import streamlit as st


def display_calculation(expression, result, previous=None):
    expression_text = escape(str(expression)) if expression else "Expression : —"
    result_text = escape(str(result)) if result not in (None, "") else "0"
    if previous:
        detail = escape(str(previous)).replace("=", "=", 1)
        previous_html = f'<div class="calc-detail"><b>Détail du calcul :</b><br>{detail}</div>'
    else:
        previous_html = '<div class="calc-detail"><b>Détail du calcul :</b><br>Prêt à calculer</div>'
    st.markdown(f'<section class="vc-screen"><div class="expression-line">Expression : {expression_text}</div><div class="main-result"><span>{result_text}</span> <small>FCFA</small></div><div class="result-detail">{previous_html}<div class="mini-result"><span>Résultat :</span><b>{result_text} FCFA</b></div></div></section>', unsafe_allow_html=True)
