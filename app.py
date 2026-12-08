"""VoiceCalc AI — calculatrice française avec saisie clavier et vocale."""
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

st.set_page_config(page_title=config.APP_TITLE, page_icon=None, layout="wide")
apply_styles()
history.initialize(config.DATABASE_PATH)

for key, default in {
    "expression": "", "calc_expression": "", "result": "0", "previous": "",
    "transcription": "", "error": "", "voice_message": "",
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def run_calculation(expression=None, transcription=None):
    """Evaluate an expression and keep the result and history in session state."""
    expr = (expression if expression is not None else st.session_state.get("calc_expression", "")).strip()
    if not expr:
        st.session_state.error = "Saisissez une expression avant de calculer."
        return False
    try:
        _, value = calculate(expr)
        st.session_state.previous = f"{expr} = {value}"
        st.session_state.result = value
        st.session_state.expression = expr
        st.session_state.error = ""
        history.add(config.DATABASE_PATH, expr, value, transcription or st.session_state.get("transcription") or None)
        return True
    except Exception as exc:
        st.session_state.error = str(exc)
        return False


def handle_voice(audio_bytes, provider):
    """Transcribe speech, set the editable expression and show its result on screen."""
    if not audio_bytes:
        st.session_state.voice_message = "Enregistrez une demande vocale avant de lancer la transcription."
        return
    try:
        spoken = transcribe(audio_bytes, provider=provider, api_key=config.OPENAI_API_KEY)
        expression = parse_french(spoken)
        # The voice panel is rendered before the expression widget. Setting its state
        # here is therefore safe, and the same run will render the recognized expression.
        st.session_state.transcription = spoken
        st.session_state.calc_expression = expression
        st.session_state.expression = expression
        if run_calculation(expression, transcription=spoken):
            st.session_state.voice_message = f"Expression comprise : {expression}. Résultat affiché sur l'écran."
        else:
            st.session_state.voice_message = "Expression reconnue. Corrigez-la sur l'écran puis relancez le calcul."
    except Exception as exc:
        st.session_state.voice_message = f"Transcription/calcul impossible : {exc}"


st.title("VoiceCalc AI")
st.caption("Calculatrice vocale intelligente — calculs, sciences et comptabilité")
calculator_col, voice_col = st.columns([2.35, 1], gap="large", vertical_alignment="top")

# Render and process the voice side first. This lets a recognized expression update
# the text input's session state before Streamlit instantiates that widget below.
with voice_col:
    st.subheader("Calcul vocal")
    st.caption("Enregistrez une demande en français : son expression et son résultat s'afficheront sur l'écran.")
    provider = st.selectbox(
        "Reconnaissance vocale", ["google", "whisper"], key="provider_select",
        format_func=lambda value: "Google" if value == "google" else "Whisper (clé API requise)",
    )
    audio = st.audio_input("Enregistrer une opération", key="voice_recording")
    if audio is not None:
        if st.button("Transcrire et calculer", key="transcribe_button", type="primary", use_container_width=True):
            handle_voice(audio.getvalue(), provider)
        st.caption("Enregistrement prêt. Appuyez sur « Transcrire et calculer ».")
    if st.session_state.transcription:
        st.markdown("**Dernière transcription**")
        st.write(st.session_state.transcription)
    if st.session_state.voice_message:
        if st.session_state.error:
            st.error(st.session_state.voice_message)
        else:
            st.success(st.session_state.voice_message)
    st.caption("Le calcul vocal est lancé automatiquement après reconnaissance. L'expression reste modifiable.")

with calculator_col:
    st.text_input(
        "Expression à calculer", key="calc_expression",
        placeholder="Ex. (2500 + 3000) × 4",
        help="L'expression reconnue par la voix apparaît ici. Vous pouvez la corriger avant de recalculer.",
    )
    st.session_state.expression = st.session_state.calc_expression
    display_calculation(st.session_state.expression, st.session_state.result, st.session_state.previous)
    if st.session_state.error:
        st.error(st.session_state.error)

st.button("Calculer l'expression", type="primary", use_container_width=True, on_click=run_calculation, key="calculate_main")
render_keyboard()

if st.session_state.result and st.session_state.result != "0":
    if st.button("Lire le résultat", key="speak_result"):
        st.components.v1.html(
            "<script>const u=new SpeechSynthesisUtterance(" + json.dumps("Le résultat est " + st.session_state.result, ensure_ascii=False) + ");u.lang='fr-FR';speechSynthesis.cancel();speechSynthesis.speak(u);</script>",
            height=0,
        )

st.divider()
with st.expander("Calculs commerciaux et comptables", expanded=False):
    mode = st.selectbox("Type de calcul", ["TVA : HT vers TTC", "TVA : TTC vers HT", "Pourcentage d'un montant", "Appliquer une remise", "Appliquer une augmentation", "Prix de vente et marge", "Bénéfice ou perte", "Taux d'évolution"])
    c1, c2 = st.columns(2)
    amount = c1.text_input("Montant / prix", value="100000", key="financial_amount")
    rate = c2.text_input("Taux (%) configurable", value=config.DEFAULT_VAT_RATE, key="financial_rate")
    extra = st.text_input("Deuxième montant (si nécessaire)", value="", key="financial_extra")
    if st.button("Effectuer le calcul comptable", key="financial_submit"):
        try:
            if mode == "TVA : HT vers TTC":
                data = vat_from_ht(amount, rate); st.write(f"HT : {data['ht']} {config.CURRENCY} · TVA ({data['rate']} %) : {data['vat']} {config.CURRENCY} · TTC : {data['ttc']} {config.CURRENCY}")
            elif mode == "TVA : TTC vers HT":
                data = vat_from_ttc(amount, rate); st.write(f"TTC : {data['ttc']} {config.CURRENCY} · HT : {data['ht']} {config.CURRENCY} · TVA : {data['vat']} {config.CURRENCY}")
            elif mode == "Pourcentage d'un montant": st.success(f"{percent_of(amount, rate)} {config.CURRENCY}")
            elif mode == "Appliquer une remise": st.success(f"Prix après remise : {apply_discount(amount, rate)} {config.CURRENCY}")
            elif mode == "Appliquer une augmentation": st.success(f"Montant après augmentation : {apply_increase(amount, rate)} {config.CURRENCY}")
            elif mode == "Prix de vente et marge":
                data = margin(amount, rate); st.write(f"Prix d'achat : {data['cost']} · Prix de vente : {data['sale_price']} · Bénéfice : {data['profit']} · Taux de marge : {data['margin_rate']} % (bénéfice/prix d'achat) · Taux de marque : {data['mark_rate']} % (bénéfice/prix de vente)")
            elif mode == "Bénéfice ou perte": st.success(f"Résultat : {profit_or_loss(amount, extra)} {config.CURRENCY} (prix de vente moins prix d'achat)")
            else:
                old, new = Decimal(amount), Decimal(extra)
                if old == 0: raise ValueError("Impossible de calculer une évolution depuis zéro.")
                st.success(f"Évolution : {((new-old)/old*100).quantize(Decimal('0.01'))} %")
        except Exception as exc: st.error(str(exc))

with st.expander("Calculatrice scientifique", expanded=False):
    scientific_function = st.selectbox("Fonction", ["Sinus", "Cosinus", "Tangente", "Logarithme népérien", "Logarithme base 10", "Factorielle", "Racine cubique"])
    scientific_value = st.text_input("Valeur", key="scientific_value", value="12")
    angle_unit = st.radio("Unité des angles", ["degrés", "radians"], horizontal=True, key="angle_unit")
    if st.button("Calculer la fonction", key="scientific_submit"):
        try:
            number = float(scientific_value)
            result = {"Sinus": lambda: trig("sin", number, angle_unit), "Cosinus": lambda: trig("cos", number, angle_unit), "Tangente": lambda: trig("tan", number, angle_unit), "Logarithme népérien": lambda: logarithm(number), "Logarithme base 10": lambda: logarithm(number, 10), "Factorielle": lambda: factorial(number), "Racine cubique": lambda: cube_root(number)}[scientific_function]()
            st.success(f"Résultat : {result}")
        except Exception as exc: st.error(str(exc))
    st.caption("Constantes disponibles au clavier : π et e. Les fonctions sin, cos, tan, log, ln, sqrt et factorial peuvent également être saisies dans l'expression.")

with st.expander("Statistiques", expanded=False):
    raw_values = st.text_input("Nombres séparés par des virgules ou des points-virgules", placeholder="12, 15, 14, 18", key="stat_values")
    if st.button("Calculer les statistiques", key="stats_submit"):
        try:
            data = summarize(parse_values(raw_values))
            st.write(f"Effectif : {data['count']} · Moyenne : {data['mean']:g} · Médiane : {data['median']:g} · Minimum : {data['min']:g} · Maximum : {data['max']:g} · Étendue : {data['range']:g} · Variance (population) : {data['variance']:g} · Écart-type (population) : {data['stddev']:g}")
        except Exception as exc: st.error(str(exc))

with st.expander("Étapes et interprétation", expanded=False):
    if st.session_state.expression:
        st.write(f"Expression vérifiée : `{st.session_state.expression}`")
        st.write("Les opérations sont analysées avec une liste blanche de nœuds mathématiques et calculées par SymPy. Les pourcentages postfixés sont convertis en fraction sur 100.")
        if st.session_state.previous: st.write(f"Dernier calcul : {st.session_state.previous}")
    else: st.info("Les étapes détaillées apparaîtront lorsque l'expression est disponible.")

with st.expander("Historique", expanded=False):
    rows = history.list_all(config.DATABASE_PATH)
    if not rows: st.caption("Aucun calcul enregistré.")
    for item in rows:
        cols = st.columns([4, 3, 2, 1])
        cols[0].write(item["expression"])
        cols[1].write(f"= {item['result']}")
        cols[2].caption(item["created_at"])
        if cols[3].button("Réutiliser", key=f"reuse_{item['id']}"):
            st.session_state.calc_expression = item["expression"]
            st.session_state.expression = item["expression"]
            st.rerun()
        if item["transcription"]: st.caption(f"Voix : {item['transcription']}")
        if st.button("Supprimer cette opération", key=f"delete_{item['id']}"):
            history.delete(config.DATABASE_PATH, item["id"]); st.rerun()
