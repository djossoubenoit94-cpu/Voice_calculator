"""Professional, responsive orange-and-white VoiceCalc AI theme."""
import streamlit as st


def apply_styles():
    st.markdown("""<style>
    :root{--orange:#F28C28;--deep:#D96B0B;--paper:#FFF8F0;--ink:#252525;--muted:#737373;--line:#E8E8E8}
    .stApp{background:#fff;color:var(--ink)}
    [data-testid="stHeader"]{background:transparent}
    .block-container{max-width:1680px;padding:1rem clamp(.8rem,2vw,2rem) 2.5rem}
    .brand-title{color:var(--orange);font-size:clamp(2rem,3vw,2.8rem);font-weight:800;letter-spacing:-.04em;line-height:1.05}
    .brand-subtitle{color:var(--muted);font-size:1rem;font-weight:600;margin-top:.25rem}
    [data-testid="stRadio"]>label{display:none}
    [data-testid="stRadio"] [role="radiogroup"]{gap:.35rem;background:var(--paper);border:1px solid #f1dfcf;border-radius:12px;padding:.4rem}
    [data-testid="stRadio"] label{font-weight:700}
    .orange-divider{height:4px;background:var(--orange);border-radius:4px;margin:.45rem 0 1rem}
    .panel-title{font-size:1.2rem;font-weight:800;margin:0 0 .65rem}
    .display-card{box-sizing:border-box;min-height:260px;border:1px solid var(--line);border-top:5px solid var(--orange);border-radius:16px;padding:clamp(18px,2.6vw,34px);margin:.35rem 0 .8rem;background:#fff;box-shadow:0 6px 24px #2525250b;display:flex;flex-direction:column;justify-content:space-between;gap:.8rem}
    .display-label{font-size:.92rem;color:var(--muted);font-weight:700;text-transform:uppercase;letter-spacing:.06em}
    .display-expression{min-height:2rem;font-size:clamp(1.25rem,2.3vw,2rem);font-weight:650;overflow-wrap:anywhere}
    .display-result{font-size:clamp(3.2rem,7vw,6.6rem);font-weight:800;letter-spacing:-.055em;line-height:1.08;overflow-wrap:anywhere}
    .display-result small{font-size:.26em;color:var(--deep);letter-spacing:0}
    .display-previous{font-size:.9rem;color:var(--muted);overflow-wrap:anywhere;border-top:1px solid var(--line);padding-top:.65rem}
    div[data-testid="stButton"] button{min-height:50px;border-radius:10px;border:1px solid #e8e8e8;background:#fff;color:var(--ink);font-weight:700;transition:background .15s,border-color .15s}
    div[data-testid="stButton"] button:hover{border-color:var(--orange);color:var(--deep)}
    div[data-testid="stButton"] button[kind="primary"]{background:var(--orange)!important;border-color:var(--orange)!important;color:#fff!important}
    [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea{border-radius:9px;border-color:#ddd;font-size:1.05rem}
    [data-testid="stAudioInput"]{background:var(--paper);border:1px solid #f1dfcf;border-radius:12px;padding:.6rem}
    [data-testid="stExpander"]{border:1px solid var(--line);border-radius:11px}
    .function-heading,.history-title{background:var(--orange);color:#fff;font-size:1.05rem;font-weight:800;padding:.75rem;border-radius:10px 10px 0 0}
    .function-item{border:1px solid var(--line);border-top:0;padding:.8rem .7rem;line-height:1.4;font-size:.9rem;background:#fff}
    .function-item:last-child{border-radius:0 0 10px 10px}
    [data-testid="stAlert"]{border-radius:10px}
    @media(max-width:850px){.block-container{padding:.65rem}.display-card{min-height:220px}.display-result{font-size:clamp(2.8rem,12vw,4.7rem)}[data-testid="stRadio"] [role="radiogroup"]{flex-wrap:wrap}}
    </style>""", unsafe_allow_html=True)
