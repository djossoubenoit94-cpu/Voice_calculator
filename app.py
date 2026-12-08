"""VoiceCalc AI — interface organisée autour du calcul vocal et du clavier."""
from decimal import Decimal
import json
import streamlit as st

import config
from core.calculator import calculate
from core.financial_calculator import apply_discount, apply_increase, margin, percent_of, profit_or_loss, vat_from_ht, vat_from_ttc
from core.parser import parse_french
from core.scientific_calculator import cube_root, factorial, logarithm, trig
from core.statistics_calculator import parse_values, summarize
from database import history
from interface.keyboard import render_keyboard
from interface.layout import display_calculation
from interface.styles import apply_styles
from voice.speech_to_text import transcribe

st.set_page_config(page_title=config.APP_TITLE, layout="wide", initial_sidebar_state="collapsed")
apply_styles()
history.initialize(config.DATABASE_PATH)

_DEFAULTS = {"expression": "", "calc_expression": "", "result": "0", "previous": "", "transcription": "", "error": "", "voice_message": ""}
for _key, _value in _DEFAULTS.items():
    if _key not in st.session_state:
        st.session_state[_key] = _value


def calculate_expression(expression=None, transcription=None):
    expr = (expression if expression is not None else st.session_state.get("calc_expression", "")).strip()
    if not expr:
        st.session_state.error = "Saisissez ou dictez une expression avant le calcul."
        return False
    try:
        _, result = calculate(expr)
        st.session_state.result = result
        st.session_state.expression = expr
        st.session_state.previous = f"{expr} = {result}"
        st.session_state.error = ""
        history.add(config.DATABASE_PATH, expr, result, transcription or st.session_state.get("transcription") or None)
        return True
    except Exception as exc:
        st.session_state.error = str(exc)
        return False


def process_voice(audio, provider):
    try:
        spoken = transcribe(audio, provider=provider, api_key=config.OPENAI_API_KEY)
        expression = parse_french(spoken)
        st.session_state.transcription = spoken
        st.session_state.calc_expression = expression
        st.session_state.expression = expression
        if calculate_expression(expression, transcription=spoken):
            st.session_state.voice_message = "Calcul terminé — expression et résultat affichés sur l'écran."
        else:
            st.session_state.voice_message = "Expression reconnue. Corrigez-la dans le champ d'expression puis relancez le calcul."
    except Exception as exc:
        st.session_state.voice_message = f"Impossible de comprendre/calculer cette demande : {exc}"


# Branded top bar inspired by the supplied reference.
brand, nav, status = st.columns([1.25, 2.4, .8], vertical_alignment="center")
with brand:
    st.markdown('<div class="brand-title">VoiceCalc AI</div><div class="brand-subtitle">Calculatrice vocale intelligente</div>', unsafe_allow_html=True)
with nav:
    st.markdown('<div class="top-nav">STANDARD　　SCIENTIFIQUE　　COMPTABLE　　STATISTIQUES</div>', unsafe_allow_html=True)
with status:
    st.markdown('<div class="online-status">● En ligne</div>', unsafe_allow_html=True)
st.markdown('<div class="orange-divider"></div>', unsafe_allow_html=True)

voice_col, calculator_col, functions_col = st.columns([1.05, 3.25, 1.05], gap="small", vertical_alignment="top")

# Process voice before creating the expression text widget so its state can be updated safely.
with voice_col:
    st.markdown('<div class="section-heading">Calcul vocal</div>', unsafe_allow_html=True)
    st.markdown('<div class="voice-hint">Parler pour calculer<br><small>Ex. « 18 pour cent de 100000 »</small></div>', unsafe_allow_html=True)
    provider = st.selectbox("Service vocal", ["google", "whisper"], key="provider_select", label_visibility="collapsed", format_func=lambda value: "Google · français" if value == "google" else "Whisper · clé API requise")
    audio = st.audio_input("Appuyer pour enregistrer", key="voice_recording")
    if audio is not None and st.button("Transcrire et calculer", key="transcribe_button", type="primary", use_container_width=True):
        process_voice(audio.getvalue(), provider)
    if st.session_state.transcription:
        st.markdown("**Texte reconnu**")
        st.markdown(f'<div class="transcript-box">{st.session_state.transcription}</div>', unsafe_allow_html=True)
    if st.session_state.voice_message:
        if st.session_state.error:
            st.error(st.session_state.voice_message)
        else:
            st.success(st.session_state.voice_message)
    with st.expander("Paramètres", expanded=False):
        st.number_input("Taux de TVA (%)", min_value=0.0, value=float(config.DEFAULT_VAT_RATE), step=0.5, key="vat_rate")
        st.radio("Mode d'angle", ["Degrés", "Radians"], horizontal=True, key="angle_mode")
        st.toggle("Lecture vocale", value=False, key="speak_enabled")

with calculator_col:
    expression_cols = st.columns([3, 1])
    with expression_cols[0]:
        st.text_input("Expression", key="calc_expression", placeholder="Ex. 100000 × 0.18", label_visibility="collapsed")
    with expression_cols[1]:
        if st.button("Effacer tout (AC)", key="clear_all", use_container_width=True):
            st.session_state.calc_expression = ""
            st.session_state.expression = ""
            st.session_state.result = "0"
            st.session_state.error = ""
            st.rerun()
    st.session_state.expression = st.session_state.calc_expression
    display_calculation(st.session_state.expression, st.session_state.result, st.session_state.previous)
    if st.session_state.error:
        st.error(st.session_state.error)
    if st.button("Calculer  =", key="calculate_main", type="primary", use_container_width=True):
        calculate_expression()
    render_keyboard()

with functions_col:
    st.markdown('<div class="function-heading">Fonctions disponibles</div>', unsafe_allow_html=True)
    st.markdown('<div class="function-item"><b>%　 Pourcentages</b><br>Calculer, augmenter, réduire</div><div class="function-item"><b>▦　 TVA & comptabilité</b><br>HT, TTC, TVA, remise, marge</div><div class="function-item"><b>√　 Puissances & racines</b><br>Carré, cube, racine carrée</div><div class="function-item"><b>∿　 Scientifique</b><br>Sinus, cosinus, tangente, log</div><div class="function-item"><b>▥　 Statistiques</b><br>Moyenne, médiane, écart-type</div>', unsafe_allow_html=True)

# Secondary calculators remain available without crowding the main screen.
with st.expander("Calculs comptables et commerciaux", expanded=False):
    mode = st.selectbox("Type de calcul", ["TVA : HT vers TTC", "TVA : TTC vers HT", "Pourcentage d'un montant", "Appliquer une remise", "Appliquer une augmentation", "Prix de vente et marge", "Bénéfice ou perte", "Taux d'évolution"], key="financial_mode")
    amount_col, rate_col = st.columns(2)
    amount = amount_col.text_input("Montant / prix", value="100000", key="financial_amount")
    rate = rate_col.text_input("Taux (%)", value=str(st.session_state.get("vat_rate", float(config.DEFAULT_VAT_RATE))), key="financial_rate")
    extra = st.text_input("Deuxième montant (bénéfice/perte ou évolution)", value="", key="financial_extra")
    if st.button("Effectuer le calcul comptable", key="financial_submit"):
        try:
            if mode == "TVA : HT vers TTC":
                d = vat_from_ht(amount, rate); st.success(f"HT : {d['ht']} {config.CURRENCY}　|　TVA : {d['vat']} {config.CURRENCY}　|　TTC : {d['ttc']} {config.CURRENCY}")
            elif mode == "TVA : TTC vers HT":
                d = vat_from_ttc(amount, rate); st.success(f"HT : {d['ht']} {config.CURRENCY}　|　TVA : {d['vat']} {config.CURRENCY}　|　TTC : {d['ttc']} {config.CURRENCY}")
            elif mode == "Pourcentage d'un montant": st.success(f"Résultat : {percent_of(amount, rate)} {config.CURRENCY}")
            elif mode == "Appliquer une remise": st.success(f"Après remise : {apply_discount(amount, rate)} {config.CURRENCY}")
            elif mode == "Appliquer une augmentation": st.success(f"Après augmentation : {apply_increase(amount, rate)} {config.CURRENCY}")
            elif mode == "Prix de vente et marge":
                d = margin(amount, rate); st.write(f"Prix d'achat : {d['cost']} · Prix de vente : {d['sale_price']} · Bénéfice : {d['profit']} · Taux de marge : {d['margin_rate']} % · Taux de marque : {d['mark_rate']} %")
            elif mode == "Bénéfice ou perte": st.success(f"Résultat : {profit_or_loss(amount, extra)} {config.CURRENCY}")
            else:
                old, new = Decimal(amount), Decimal(extra)
                if old == 0: raise ValueError("Impossible de calculer une évolution depuis zéro.")
                st.success(f"Évolution : {((new-old)/old*100).quantize(Decimal('0.01'))} %")
        except Exception as exc: st.error(str(exc))

with st.expander("Calculatrice scientifique", expanded=False):
    func = st.selectbox("Fonction", ["Sinus", "Cosinus", "Tangente", "Logarithme népérien", "Logarithme base 10", "Factorielle", "Racine cubique"], key="scientific_function")
    value = st.text_input("Valeur", "12", key="scientific_value")
    if st.button("Calculer la fonction", key="scientific_submit"):
        try:
            x = float(value); unit = st.session_state.get("angle_mode", "Degrés").lower()
            result = {"Sinus": lambda: trig("sin", x, unit), "Cosinus": lambda: trig("cos", x, unit), "Tangente": lambda: trig("tan", x, unit), "Logarithme népérien": lambda: logarithm(x), "Logarithme base 10": lambda: logarithm(x, 10), "Factorielle": lambda: factorial(x), "Racine cubique": lambda: cube_root(x)}[func]()
            st.success(f"Résultat : {result}")
        except Exception as exc: st.error(str(exc))

with st.expander("Statistiques", expanded=False):
    values = st.text_input("Nombres séparés par des virgules", placeholder="12, 15, 14, 18", key="stat_values")
    if st.button("Calculer les statistiques", key="stats_submit"):
        try:
            d = summarize(parse_values(values)); st.write(f"Moyenne : {d['mean']:g} · Médiane : {d['median']:g} · Min : {d['min']:g} · Max : {d['max']:g} · Étendue : {d['range']:g} · Variance : {d['variance']:g} · Écart-type : {d['stddev']:g}")
        except Exception as exc: st.error(str(exc))

# History table at the foot of the page, like the supplied design.
st.markdown('<div class="history-title">Historique des calculs</div>', unsafe_allow_html=True)
rows = history.list_all(config.DATABASE_PATH)
if not rows:
    st.caption("Aucun calcul enregistré.")
else:
    header = st.columns([1.2, 2.4, 1.4, 1.2, 1.5])
    for col, label in zip(header, ["Date", "Expression", "Résultat", "Type", "Action"]): col.markdown(f"**{label}**")
    for item in rows:
        cols = st.columns([1.2, 2.4, 1.4, 1.2, 1.5])
        cols[0].caption(item["created_at"])
        cols[1].write(item["expression"])
        cols[2].write(f"{item['result']} {config.CURRENCY}")
        cols[3].write("Calcul vocal" if item["transcription"] else "Calcul simple")
        buttons = cols[4].columns(2)
        if buttons[0].button("Réutiliser", key=f"reuse_{item['id']}"):
            st.session_state.calc_expression = item["expression"]
            st.rerun()
        if buttons[1].button("Supprimer", key=f"delete_{item['id']}"):
            history.delete(config.DATABASE_PATH, item["id"])
            st.rerun()
        if item["transcription"]: st.caption(f"Transcription : {item['transcription']}")
