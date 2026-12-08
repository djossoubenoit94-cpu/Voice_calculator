"""VoiceCalc AI: calculatrice sécurisée avec saisie clavier et vocale."""
from decimal import Decimal
import json
import streamlit as st

import config
from core.calculator import calculate
from core.financial_calculator import (
    apply_discount, apply_increase, margin, percent_of, profit_or_loss,
    vat_from_ht, vat_from_ttc,
)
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

_DEFAULTS = {
    "calc_expression": "", "expression": "", "result": "0", "previous": "",
    "transcription": "", "voice_message": "", "error": "", "active_mode": "Standard",
    "undo_stack": [], "show_history": True,
}
for _key, _value in _DEFAULTS.items():
    if _key not in st.session_state:
        st.session_state[_key] = _value


def calculate_expression():
    """Evaluate only after an explicit user action; save successful results."""
    expr = st.session_state.get("calc_expression", "").strip()
    if not expr:
        st.session_state.error = "Saisissez ou dictez une expression avant de calculer."
        return
    try:
        _, value = calculate(expr)
        st.session_state.result = value
        st.session_state.expression = expr
        st.session_state.previous = f"{expr} = {value}"
        st.session_state.error = ""
        history.add(
            config.DATABASE_PATH, expr, value,
            st.session_state.get("transcription", "").strip() or None,
        )
    except (ValueError, ArithmeticError, TypeError) as exc:
        st.session_state.error = str(exc)


def transcribe_recording(audio_bytes, provider):
    """Transcribe audio and propose an editable expression, never calculate it."""
    if not audio_bytes:
        st.session_state.voice_message = "Enregistrez une demande avant de lancer la transcription."
        return
    try:
        with st.spinner("Transcription en français en cours…"):
            spoken = transcribe(
                audio_bytes, provider=provider, api_key=config.OPENAI_API_KEY or None,
            )
        st.session_state.transcription = spoken
        try:
            st.session_state.calc_expression = parse_french(spoken)
            st.session_state.expression = st.session_state.calc_expression
            st.session_state.voice_message = "Expression proposée. Vérifiez-la, modifiez-la si besoin, puis appuyez sur =."
            st.session_state.error = ""
        except ValueError as exc:
            st.session_state.voice_message = "Transcription obtenue, mais la demande est ambiguë. Corrigez la transcription ou saisissez l'expression vous-même."
            st.session_state.error = str(exc)
    except Exception as exc:
        st.session_state.voice_message = f"Transcription impossible : {exc}"


def interpret_transcription():
    """Update the expression from the user-corrected transcript without evaluating."""
    try:
        expression = parse_french(st.session_state.get("transcription", ""))
        st.session_state.calc_expression = expression
        st.session_state.expression = expression
        st.session_state.error = ""
        st.session_state.voice_message = "Expression proposée. Vérifiez-la puis appuyez sur = pour calculer."
    except ValueError as exc:
        st.session_state.error = str(exc)


def speak_result():
    text = f"Le résultat est {st.session_state.get('result', '0')} {config.CURRENCY}."
    safe_text = json.dumps(text, ensure_ascii=False)
    st.components.v1.html(
        f"<script>if ('speechSynthesis' in window) {{ const u = new SpeechSynthesisUtterance({safe_text}); u.lang='fr-FR'; window.speechSynthesis.cancel(); window.speechSynthesis.speak(u); }}</script>",
        height=0,
    )


# Header and navigation.
brand, mode_column, history_column = st.columns([1.3, 2.4, .9], vertical_alignment="center")
with brand:
    st.markdown('<div class="brand-title">VoiceCalc AI</div><div class="brand-subtitle">Calculatrice vocale intelligente</div>', unsafe_allow_html=True)
with mode_column:
    st.radio(
        "Mode de calcul", ["Standard", "Scientifique", "Comptable", "Statistiques"],
        key="active_mode", horizontal=True, label_visibility="collapsed",
    )
with history_column:
    if st.button("Historique", key="toggle_history", use_container_width=True):
        st.session_state.show_history = not st.session_state.show_history
st.markdown('<div class="orange-divider"></div>', unsafe_allow_html=True)

voice_col, calculator_col, info_col = st.columns([1.05, 3.2, 1.05], gap="small", vertical_alignment="top")

with voice_col:
    st.markdown('<div class="panel-title">Calcul vocal</div>', unsafe_allow_html=True)
    provider = st.selectbox(
        "Fournisseur vocal", ["google", "whisper"], key="provider_select",
        format_func=lambda value: "Google · Internet requis" if value == "google" else "Whisper · clé API requise",
    )
    audio = st.audio_input("Enregistrer une demande en français", key="voice_recording")
    if audio is not None and st.button("Transcrire", key="transcribe_button", type="primary", use_container_width=True):
        transcribe_recording(audio.getvalue(), provider)
    st.text_area("Transcription (modifiable)", key="transcription", height=90, placeholder="La transcription apparaîtra ici. Vous pouvez la corriger.")
    if st.button("Interpréter la transcription", key="interpret_transcript", use_container_width=True):
        interpret_transcription()
    if st.session_state.voice_message:
        st.info(st.session_state.voice_message)
    with st.expander("Paramètres", expanded=False):
        st.number_input("Taux de TVA (%)", min_value=0.0, value=float(config.DEFAULT_VAT_RATE), step=0.5, key="vat_rate")
        st.radio("Unité des angles", ["Degrés", "Radians"], horizontal=True, key="angle_mode")
        st.toggle("Lecture vocale disponible", value=False, key="speak_enabled")

with calculator_col:
    input_col, clear_col, undo_col = st.columns([5, 1.25, .8], vertical_alignment="center")
    input_col.text_input("Expression à calculer", key="calc_expression", placeholder="Ex. (2500 + 3000) × 4", label_visibility="collapsed")
    if clear_col.button("AC", key="clear_expression", help="Effacer toute l'expression", use_container_width=True):
        st.session_state.undo_stack.append(st.session_state.calc_expression)
        st.session_state.calc_expression = ""
        st.session_state.expression = ""
        st.session_state.error = ""
        st.session_state.result = "0"
        st.rerun()
    if undo_col.button("Annuler", key="undo_expression", help="Annuler la dernière modification", use_container_width=True):
        if st.session_state.undo_stack:
            st.session_state.calc_expression = st.session_state.undo_stack.pop()
            st.session_state.expression = st.session_state.calc_expression
            st.rerun()
    st.session_state.expression = st.session_state.calc_expression
    display_calculation(st.session_state.expression, st.session_state.result, st.session_state.previous)
    if st.session_state.error:
        st.error(st.session_state.error)
    render_keyboard(on_equal=calculate_expression)
    if st.session_state.get("speak_enabled") and st.button("Lire le résultat", key="speak_result"):
        speak_result()

with info_col:
    st.markdown('<div class="function-heading">Fonctions disponibles</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="function-item"><b>Pourcentages</b><br>Pourcentage, remise, augmentation</div>'
        '<div class="function-item"><b>TVA et comptabilité</b><br>HT, TTC, marge et bénéfice</div>'
        '<div class="function-item"><b>Puissances et racines</b><br>Carré, puissance, racine</div>'
        '<div class="function-item"><b>Calcul scientifique</b><br>Trigonométrie, logarithme, factorielle</div>'
        '<div class="function-item"><b>Statistiques</b><br>Moyenne, médiane, variance</div>',
        unsafe_allow_html=True,
    )

# Additional calculators use real existing calculation modules.
if st.session_state.active_mode == "Comptable":
    with st.expander("Calculs comptables et commerciaux", expanded=True):
        operation = st.selectbox("Opération", ["TVA : HT vers TTC", "TVA : TTC vers HT", "Pourcentage d'un montant", "Appliquer une remise", "Appliquer une augmentation", "Prix de vente et marge", "Bénéfice ou perte", "Taux d'évolution"], key="financial_operation")
        c1, c2 = st.columns(2)
        amount = c1.text_input("Montant / prix", "100000", key="financial_amount")
        rate = c2.text_input("Taux (%)", str(st.session_state.vat_rate), key="financial_rate")
        extra = c1.text_input("Deuxième montant (si nécessaire)", "", key="financial_extra")
        if st.button("Effectuer le calcul", key="financial_submit", type="primary"):
            try:
                if operation == "TVA : HT vers TTC":
                    d = vat_from_ht(amount, rate); st.success(f"HT : {d['ht']} · TVA : {d['vat']} · TTC : {d['ttc']} {config.CURRENCY}")
                elif operation == "TVA : TTC vers HT":
                    d = vat_from_ttc(amount, rate); st.success(f"HT : {d['ht']} · TVA : {d['vat']} · TTC : {d['ttc']} {config.CURRENCY}")
                elif operation == "Pourcentage d'un montant": st.success(f"Résultat : {percent_of(amount, rate)} {config.CURRENCY}")
                elif operation == "Appliquer une remise": st.success(f"Après remise : {apply_discount(amount, rate)} {config.CURRENCY}")
                elif operation == "Appliquer une augmentation": st.success(f"Après augmentation : {apply_increase(amount, rate)} {config.CURRENCY}")
                elif operation == "Prix de vente et marge":
                    d = margin(amount, rate); st.success(f"Prix de vente : {d['sale_price']} · Bénéfice : {d['profit']} · Marge : {d['margin_rate']} % · Marque : {d['mark_rate']} %")
                elif operation == "Bénéfice ou perte": st.success(f"Résultat : {profit_or_loss(amount, extra)} {config.CURRENCY}")
                else:
                    old, new = Decimal(amount.replace(",", ".")), Decimal(extra.replace(",", "."))
                    if old == 0: raise ValueError("Impossible de calculer une évolution depuis zéro.")
                    st.success(f"Évolution : {((new-old)/old*100).quantize(Decimal('0.01'))} %")
            except Exception as exc:
                st.error(str(exc))

elif st.session_state.active_mode == "Scientifique":
    with st.expander("Calculatrice scientifique", expanded=True):
        function = st.selectbox("Fonction", ["Sinus", "Cosinus", "Tangente", "Logarithme népérien", "Logarithme base 10", "Factorielle", "Racine cubique"], key="scientific_function")
        value = st.text_input("Valeur", "12", key="scientific_value")
        if st.button("Calculer la fonction", key="scientific_submit", type="primary"):
            try:
                x = float(value.replace(",", ".")); unit = st.session_state.angle_mode.lower()
                result = {
                    "Sinus": lambda: trig("sin", x, unit), "Cosinus": lambda: trig("cos", x, unit),
                    "Tangente": lambda: trig("tan", x, unit), "Logarithme népérien": lambda: logarithm(x),
                    "Logarithme base 10": lambda: logarithm(x, 10), "Factorielle": lambda: factorial(x),
                    "Racine cubique": lambda: cube_root(x),
                }[function]()
                st.success(f"Résultat : {result}")
            except Exception as exc:
                st.error(str(exc))

elif st.session_state.active_mode == "Statistiques":
    with st.expander("Statistiques", expanded=True):
        raw_values = st.text_input("Valeurs séparées par des virgules ou des points-virgules", "12, 15, 14, 18", key="stat_values")
        if st.button("Calculer les statistiques", key="stats_submit", type="primary"):
            try:
                d = summarize(parse_values(raw_values))
                st.write(f"Effectif : {d['count']} · Somme : {sum(parse_values(raw_values)):g} · Moyenne : {d['mean']:g} · Médiane : {d['median']:g} · Min : {d['min']:g} · Max : {d['max']:g} · Variance : {d['variance']:g} · Écart-type : {d['stddev']:g}")
            except Exception as exc:
                st.error(str(exc))

# Real SQLite-backed history controls.
if st.session_state.show_history:
    st.markdown('<div class="history-title">Historique des calculs</div>', unsafe_allow_html=True)
    history_rows = history.list_all(config.DATABASE_PATH)
    clear_col, _ = st.columns([1, 5])
    if history_rows and clear_col.button("Effacer tout l'historique", key="clear_history"):
        history.clear_all(config.DATABASE_PATH)
        st.rerun()
    if not history_rows:
        st.caption("Aucun calcul enregistré.")
    else:
        headings = st.columns([1.35, 2.4, 1.25, 1.6])
        for col, label in zip(headings, ["Date", "Expression", "Résultat", "Actions"]): col.markdown(f"**{label}**")
        for item in history_rows:
            cols = st.columns([1.35, 2.4, 1.25, 1.6])
            cols[0].caption(item["created_at"])
            cols[1].write(item["expression"])
            cols[2].write(f"{item['result']} {config.CURRENCY}")
            actions = cols[3].columns(2)
            if actions[0].button("Réutiliser", key=f"reuse_{item['id']}"):
                st.session_state.undo_stack.append(st.session_state.calc_expression)
                st.session_state.calc_expression = item["expression"]
                st.session_state.expression = item["expression"]
                st.rerun()
            if actions[1].button("Supprimer", key=f"delete_{item['id']}"):
                history.delete(config.DATABASE_PATH, item["id"])
                st.rerun()
            if item["transcription"]:
                st.caption(f"Transcription : {item['transcription']}")
