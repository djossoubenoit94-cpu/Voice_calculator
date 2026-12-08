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
    "transcription": "", "error": "", "last_voice_audio": None,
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
    """Transcribe, transfer the parsed expression to the display and calculate it."""
    if not audio_bytes:
        st.session_state.error = "Enregistrez une demande vocale avant de lancer la transcription."
        return
    try:
        spoken = transcribe(audio_bytes, provider=provider, api_key=config.OPENAI_API_KEY)
        expression = parse_french(spoken)
        # Set the widget value before it is rendered in the left-hand column.
        st.session_state.transcription = spoken
        st.session_state.calc_expression = expression
        st.session_state.expression = expression
        # A successfully understood spoken request is calculated immediately;
        # the expression remains editable and can be recalculated after correction.
        run_calculation(expression, transcription=spoken)
    except Exception as exc:
        st.session_state.transcription = st.session_state.get("transcription", "")
        st.session_state.error = str(exc)


st.title("VoiceCalc AI")
st.caption("Calculatrice vocale intelligente — calculs, sciences et comptabilité")

# Keep the microphone controls directly beside the calculator display.
calculator_col, voice_col = st.columns([2.35, 1], gap="large", vertical_alignment="top")
with calculator_col:
    st.text_input(
        "Expression à calculer",
        key="calc_expression",
        placeholder="Ex. (2500 + 3000) × 4",
        help="L'expression reconnue par la voix apparaît ici. Vous pouvez la corriger avant de recalculer.",
    )
    st.session_state.expression = st.session_state.calc_expression
    display_calculation(st.session_state.expression, st.session_state.result, st.session_state.previous)
    if st.session_state.error:
        st.error(st.session_state.error)

with voice_col:
    st.subheader("Calcul vocal")
    st.caption("Enregistrez votre demande en français. L'expression sera affichée et calculée automatiquement.")
    provider = st.selectbox("Reconnaissance vocale", ["google", "whisper"], key="provider_select", format_func=lambda value: "Google" if value == "google" else "Whisper (clé API requise)")
    audio = st.audio_input("Enregistrer une opération", key="voice_recording")
    if audio is not None:
        st.audio(audio, format="audio/wav")
        if st.button("Transcrire et calculer", key="transcribe_button", type="primary", use_container_width=True):
            handle_voice(audio.getvalue(), provider)
            # Re-render in the same run so the expression and result update immediately.
            st.rerun()
    if st.session_state.transcription:
        st.markdown("**Dernière transcription**")
        st.write(st.session_state.transcription)
    st.caption("Vérifiez l'expression à gauche. Vous pouvez la modifier puis appuyer sur Calculer.")

# The main expression remains editable after voice processing.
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
                d = margin(amount, rate); st.write(f"Prix d'achat : {d['cost']} · Prix de vente : {d['sale_price']} · Bénéfice : {d['profit']} · Taux de marge : {d['margin_rate']} % (bénéfice/prix d'achat) · Taux de marque : {d['mark_rate']} % (bénéfice/prix de vente)")
            elif mode == "Bénéfice ou perte": st.success(f"Résultat : {profit_or_loss(amount, extra)} {config.CURRENCY} (prix de vente moins prix d'achat)")
            else:
                old, new = Decimal(amount), Decimal(extra)
                if old == 0: raise ValueError("Impossible de calculer une évolution depuis zéro.")
                st.success(f"Évolution : {((new-old)/old*100).quantize(Decimal('0.01'))} %")
        except Exception as exc: st.error(str(exc))

with st.expander("Calculatrice scientifique", expanded=False):
    sci = st.selectbox("Fonction", ["Sinus", "Cosinus", "Tangente", "Logarithme népérien", "Logarithme base 10", "Factorielle", "Racine cubique"])
    value = st.text_input("Valeur", key="scientific_value", value="12")
    unit = st.radio("Unité des angles", ["degrés", "radians"], horizontal=True, key="angle_unit")
    if st.button("Calculer la fonction", key="scientific_submit"):
        try:
            x = float(value)
            result = {"Sinus": lambda: trig("sin", x, unit), "Cosinus": lambda: trig("cos", x, unit), "Tangente": lambda: trig("tan", x, unit), "Logarithme népérien": lambda: logarithm(x), "Logarithme base 10": lambda: logarithm(x, 10), "Factorielle": lambda: factorial(x), "Racine cubique": lambda: cube_root(x)}[sci]()
            st.success(f"Résultat : {result}")
        except Exception as exc: st.error(str(exc))
    st.caption("Constantes disponibles au clavier : π et e. Les fonctions sin, cos, tan, log, ln, sqrt et factorial peuvent également être saisies dans l'expression.")

with st.expander("Statistiques", expanded=False):
    raw = st.text_input("Nombres séparés par des virgules ou des points-virgules", placeholder="12, 15, 14, 18", key="stat_values")
    if st.button("Calculer les statistiques", key="stats_submit"):
        try:
            d = summarize(parse_values(raw))
            st.write(f"Effectif : {d['count']} · Moyenne : {d['mean']:g} · Médiane : {d['median']:g} · Minimum : {d['min']:g} · Maximum : {d['max']:g} · Étendue : {d['range']:g} · Variance (population) : {d['variance']:g} · Écart-type (population) : {d['stddev']:g}")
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
