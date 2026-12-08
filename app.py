"""VoiceCalc AI — calculatrice vocale orange, centralisée et fonctionnelle."""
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

st.set_page_config(page_title=config.APP_TITLE, page_icon="🎙️", layout="wide", initial_sidebar_state="collapsed")
apply_styles()
history.initialize(config.DATABASE_PATH)

for key, default in {"expression":"", "calc_expression":"", "result":"0", "previous":"", "transcription":"", "error":"", "voice_message":"", "active_mode":"Standard"}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def calculate_expression(expression=None, transcription=None):
    expr = (expression if expression is not None else st.session_state.calc_expression).strip()
    if not expr:
        st.session_state.error = "Saisissez ou dictez une expression avant de calculer."
        return False
    try:
        _, value = calculate(expr)
        st.session_state.previous = f"{expr} = {value}"
        st.session_state.result = value
        st.session_state.expression = expr
        st.session_state.error = ""
        history.add(config.DATABASE_PATH, expr, value, transcription or st.session_state.transcription or None)
        return True
    except Exception as exc:
        st.session_state.error = str(exc)
        return False


def process_voice(audio_bytes, provider):
    if not audio_bytes:
        st.session_state.voice_message = "Enregistrez une demande avant la transcription."
        return
    try:
        spoken = transcribe(audio_bytes, provider=provider, api_key=config.OPENAI_API_KEY)
        expression = parse_french(spoken)
        st.session_state.transcription = spoken
        st.session_state.calc_expression = expression
        st.session_state.expression = expression
        if calculate_expression(expression, spoken):
            st.session_state.voice_message = "Calcul terminé."
        else:
            st.session_state.voice_message = "Corrigez l'expression puis relancez le calcul."
    except Exception as exc:
        st.session_state.voice_message = f"Échec de la transcription : {exc}"


# Header
brand, nav, status = st.columns([1.25, 2.5, .8], vertical_alignment="center")
with brand:
    st.markdown('<div class="vc-brand"><div class="vc-mic">●</div><div><b>VoiceCalc AI</b><span>Calculatrice vocale intelligente</span></div></div>', unsafe_allow_html=True)
with nav:
    choices = ["Standard", "Scientifique", "Comptable", "Statistiques"]
    selected = st.segmented_control("Catégorie", choices, key="active_mode", selection_mode="single", label_visibility="collapsed")
    if selected:
        st.session_state.active_mode = selected
with status:
    hist_clicked = st.button("⏱  Historique", key="header_history", use_container_width=True)
st.markdown('<div class="vc-orange-line"></div>', unsafe_allow_html=True)

# Main workspace
voice_col, calc_col, function_col = st.columns([1.02, 3.15, 1.05], gap="small", vertical_alignment="top")

with voice_col:
    st.markdown('<div class="panel-title">Calcul vocal</div>', unsafe_allow_html=True)
    st.markdown('<div class="mic-card"><div class="mic-orb">●</div><b>Parler pour calculer</b><br><small>Dites par exemple :<br>« 18 pour cent de 100000 »</small></div>', unsafe_allow_html=True)
    provider = st.selectbox("Reconnaissance", ["google", "whisper"], key="provider_select", label_visibility="collapsed", format_func=lambda v: "Google · français" if v == "google" else "Whisper · clé API")
    audio = st.audio_input("Appuyer pour enregistrer", key="voice_recording")
    if audio is not None and st.button("Écoute en cours…", key="transcribe_button", type="primary", use_container_width=True):
        process_voice(audio.getvalue(), provider)
    st.markdown("**Texte reconnu :**")
    st.markdown(f'<div class="text-box">{st.session_state.transcription or "—"}</div>', unsafe_allow_html=True)
    st.markdown("**Expression comprise :**")
    st.markdown(f'<div class="text-box">{st.session_state.expression or "—"}</div>', unsafe_allow_html=True)
    if st.session_state.voice_message:
        st.success(st.session_state.voice_message)
    if st.button("Modifier l'expression", key="edit_expression", use_container_width=True):
        st.session_state.active_mode = "Standard"

    with st.expander("Paramètres", expanded=False):
        st.number_input("Taux TVA (%)", min_value=0.0, value=float(config.DEFAULT_VAT_RATE), step=0.5, key="vat_rate")
        st.radio("Mode d'angle", ["Degrés", "Radians"], horizontal=True, key="angle_mode")
        speak = st.toggle("Lecture vocale", value=False, key="speak_enabled")

with calc_col:
    top = st.columns([3.5, 1])
    top[0].text_input("Expression", key="calc_expression", placeholder="Ex. 100000 × 0.18", label_visibility="collapsed")
    if top[1].button("Effacer tout (AC)", key="clear_all_top", use_container_width=True):
        st.session_state.calc_expression = ""
        st.session_state.expression = ""
        st.session_state.result = "0"
        st.session_state.previous = ""
        st.session_state.error = ""
        st.rerun()
    st.session_state.expression = st.session_state.calc_expression
    display_calculation(st.session_state.expression, st.session_state.result, st.session_state.previous)
    if st.session_state.error:
        st.error(st.session_state.error)
    render_keyboard(on_equal=calculate_expression)

with function_col:
    st.markdown('<div class="function-header">Fonctions disponibles</div>', unsafe_allow_html=True)
    function_items = [("%", "Pourcentages", "Calculer, augmenter, réduire", "Comptable"), ("▦", "TVA & Comptabilité", "HT, TTC, TVA, remise, marge", "Comptable"), ("√", "Puissances & Racines", "Carré, cube, racine carrée", "Scientifique"), ("∿", "Scientifique", "Sinus, cosinus, tangente, log", "Scientifique"), ("▥", "Statistiques", "Moyenne, médiane, écart-type", "Statistiques")]
    for i, (icon, title, detail, mode) in enumerate(function_items):
        if st.button(f"{icon}  {title}\n{detail}", key=f"function_{i}", use_container_width=True):
            st.session_state.active_mode = mode

# Mode panels
mode = st.session_state.active_mode
if mode == "Comptable":
    with st.expander("Calculs comptables et commerciaux", expanded=True):
        operation = st.selectbox("Type de calcul", ["TVA : HT vers TTC", "TVA : TTC vers HT", "Pourcentage d'un montant", "Appliquer une remise", "Appliquer une augmentation", "Prix de vente et marge", "Bénéfice ou perte", "Taux d'évolution"])
        c1, c2 = st.columns(2)
        amount = c1.text_input("Montant / prix", "100000", key="financial_amount")
        rate = c2.text_input("Taux (%)", str(st.session_state.vat_rate), key="financial_rate")
        extra = c1.text_input("Deuxième montant", "", key="financial_extra")
        if st.button("Calculer", key="financial_submit", type="primary"):
            try:
                if operation == "TVA : HT vers TTC": d = vat_from_ht(amount, rate); st.success(f"HT : {d['ht']} · TVA : {d['vat']} · TTC : {d['ttc']} FCFA")
                elif operation == "TVA : TTC vers HT": d = vat_from_ttc(amount, rate); st.success(f"HT : {d['ht']} · TVA : {d['vat']} · TTC : {d['ttc']} FCFA")
                elif operation == "Pourcentage d'un montant": st.success(f"Résultat : {percent_of(amount, rate)} FCFA")
                elif operation == "Appliquer une remise": st.success(f"Après remise : {apply_discount(amount, rate)} FCFA")
                elif operation == "Appliquer une augmentation": st.success(f"Après augmentation : {apply_increase(amount, rate)} FCFA")
                elif operation == "Prix de vente et marge": d = margin(amount, rate); st.success(f"Prix de vente : {d['sale_price']} · Bénéfice : {d['profit']} · Marge : {d['margin_rate']} %")
                elif operation == "Bénéfice ou perte": st.success(f"Résultat : {profit_or_loss(amount, extra)} FCFA")
                else:
                    old, new = Decimal(amount), Decimal(extra)
                    if old == 0: raise ValueError("Division depuis zéro impossible.")
                    st.success(f"Évolution : {((new-old)/old*100).quantize(Decimal('0.01'))} %")
            except Exception as exc: st.error(str(exc))

elif mode == "Scientifique":
    with st.expander("Calculatrice scientifique", expanded=True):
        func = st.selectbox("Fonction", ["Sinus", "Cosinus", "Tangente", "Logarithme népérien", "Logarithme base 10", "Factorielle", "Racine cubique"])
        value = st.text_input("Valeur", "12")
        if st.button("Calculer", type="primary", key="scientific_submit"):
            try:
                x = float(value); unit = st.session_state.angle_mode.lower()
                result = {"Sinus":lambda:trig("sin",x,unit), "Cosinus":lambda:trig("cos",x,unit), "Tangente":lambda:trig("tan",x,unit), "Logarithme népérien":lambda:logarithm(x), "Logarithme base 10":lambda:logarithm(x,10), "Factorielle":lambda:factorial(x), "Racine cubique":lambda:cube_root(x)}[func]()
                st.success(f"Résultat : {result}")
            except Exception as exc: st.error(str(exc))

elif mode == "Statistiques":
    with st.expander("Statistiques", expanded=True):
        raw = st.text_input("Nombres séparés par des virgules", "12, 15, 14, 18")
        if st.button("Calculer", type="primary", key="stats_submit"):
            try:
                d=summarize(parse_values(raw)); st.write(f"Effectif : {d['count']} · Moyenne : {d['mean']:g} · Médiane : {d['median']:g} · Min : {d['min']:g} · Max : {d['max']:g} · Écart-type : {d['stddev']:g}")
            except Exception as exc: st.error(str(exc))

# History
history_open = hist_clicked
if history_open:
    st.session_state.history_open = not st.session_state.get("history_open", False)
if st.session_state.get("history_open", False) or mode == "Standard":
    st.markdown('<div class="history-header"><b>Historique des calculs</b><span><button>Tout effacer</button></span></div>', unsafe_allow_html=True)
    rows = history.list_all(config.DATABASE_PATH)
    if not rows:
        st.caption("Aucun calcul enregistré.")
    else:
        cols = st.columns([1.1,2.5,1.4,1.2,1.4])
        for c,label in zip(cols,["Date","Expression","Résultat","Type","Action"]): c.markdown(f"**{label}**")
        for item in rows:
            cols=st.columns([1.1,2.5,1.4,1.2,1.4])
            cols[0].caption(item["created_at"])
            cols[1].write(item["expression"])
            cols[2].write(f"{item['result']} FCFA")
            cols[3].write("Pourcentage" if "%" in item["expression"] else ("Calcul vocal" if item["transcription"] else "Calcul simple"))
            act=cols[4].columns(2)
            if act[0].button("Réutiliser",key=f"reuse_{item['id']}"):
                st.session_state.calc_expression=item["expression"]
                st.session_state.expression=item["expression"]
                st.rerun()
            if act[1].button("Supprimer",key=f"delete_{item['id']}"):
                history.delete(config.DATABASE_PATH,item["id"])
                st.rerun()
