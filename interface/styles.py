"""Orange-and-white styling based on the provided VoiceCalc AI reference."""
import streamlit as st


def apply_styles():
    st.markdown("""<style>
    :root{--orange:#ff7900;--orange-dark:#e96b00;--ink:#111827;--muted:#64748b;--line:#f2d9c6;--pale:#fff8f2;--white:#fff}
    .stApp{background:#fff;color:var(--ink)}
    [data-testid="stHeader"]{background:transparent}
    .block-container{max-width:1800px;padding:1.35rem clamp(.8rem,2vw,2rem) 2rem}
    .brand-title{color:#fff;font-size:clamp(2rem,3.3vw,3rem);font-weight:850;letter-spacing:-.05em;line-height:1.05}
    .brand-subtitle{color:#fff;font-size:1.05rem;font-weight:650;margin-top:.25rem}
    .top-nav{background:#fff4ea;border:1px solid #ffd1a8;border-radius:16px;padding:1.1rem .75rem;text-align:center;color:#111827;font-weight:750;font-size:clamp(.8rem,1.2vw,1.15rem);white-space:nowrap;box-shadow:0 4px 14px #9a400018}
    .online-status{color:#fff;font-weight:750;text-align:right;font-size:1.05rem}
    .orange-divider{height:6px;border-radius:8px;background:#ff7900;margin:.35rem 0 1.05rem}
    div[data-testid="stVerticalBlock"]:has(.brand-title){background:linear-gradient(100deg,#ff830b,#f66c00);padding:1rem 1.2rem;border-radius:18px;margin-bottom:.6rem}
    .section-heading{font-size:1.35rem;font-weight:800;margin:.2rem 0 .75rem}
    .voice-hint{background:#fff;border:1px solid var(--line);border-radius:16px;text-align:center;padding:1.1rem .6rem;margin-bottom:.8rem;font-weight:750;font-size:1.25rem}
    .voice-hint small{font-size:.92rem;font-weight:450;color:#475569}
    [data-testid="stAudioInput"]{background:#fff8f2;border:1px solid #ffd1a8;border-radius:18px;padding:1.2rem .65rem;min-height:180px;display:flex;align-items:center;justify-content:center}
    [data-testid="stAudioInput"] button{width:128px!important;height:128px!important;max-width:128px!important;min-height:128px!important;border-radius:50%!important;background:linear-gradient(145deg,#ff9a17,#f56d00)!important;border:0!important;color:#fff!important;box-shadow:0 8px 18px #ef7c2430}
    [data-testid="stAudioInput"] button svg{width:42px!important;height:42px!important}
    [data-testid="stAudioInput"] label{font-size:1rem!important;font-weight:700!important}
    .transcript-box{background:#fff2e5;border:1px solid #ffd9b7;border-radius:12px;padding:.7rem;font-size:1rem;overflow-wrap:anywhere}
    [data-testid="stTextInput"] input{min-height:3rem;border-radius:11px;border:1px solid #f0cdb3;font-size:1.15rem}
    .display-card{box-sizing:border-box;width:100%;min-height:clamp(260px,28vw,360px);display:flex;flex-direction:column;justify-content:space-between;gap:1rem;background:#fff;border:1px solid #f4d8c2;border-radius:20px;padding:clamp(20px,3vw,38px);margin:.35rem 0 .8rem;box-shadow:0 4px 18px #7c3d1010;overflow:hidden}
    .display-label{color:#a44908;font-weight:800;letter-spacing:.04em;font-size:1.05rem}
    .display-expression{min-height:2.4rem;color:#111827;font-size:clamp(1.3rem,2.4vw,2rem);font-weight:650;overflow-wrap:anywhere}
    .display-result{color:#101318;font-size:clamp(4rem,8vw,7.2rem);font-weight:850;letter-spacing:-.06em;line-height:1.02;overflow-wrap:anywhere}
    .display-previous{color:#64748b;font-size:.95rem;overflow-wrap:anywhere}
    div.stButton>button{min-height:60px;border-radius:13px;border:1px solid #e8cdbb;background:#fff;color:#111827;font-size:clamp(1.1rem,1.7vw,1.55rem);font-weight:750;box-shadow:0 2px 6px #60330d12;transition:.15s}
    div.stButton>button:hover{border-color:var(--orange);color:var(--orange-dark);transform:translateY(-1px)}
    div.stButton>button[kind="primary"]{background:linear-gradient(140deg,#ff8a00,#f36c00);border-color:#ff7900;color:#fff;box-shadow:0 4px 12px #f0781833}
    .function-heading,.history-title{background:#ff7900;color:white;font-size:1.15rem;font-weight:800;padding:.8rem;border-radius:12px 12px 0 0}
    .function-item{background:#fff;border:1px solid #f3e5da;border-top:0;padding:1rem .75rem;font-size:.93rem;line-height:1.45}
    .function-item:last-child{border-radius:0 0 12px 12px}
    [data-testid="stExpander"]{border:1px solid var(--line);border-radius:13px;background:#fff}
    .history-title{margin-top:1rem}
    [data-testid="stHorizontalBlock"]:has(>[data-testid="column"] [data-testid="stCaptionContainer"]){align-items:center}
    hr{border-color:#f1ddce}
    @media(max-width:850px){.block-container{padding:.75rem}.top-nav{white-space:normal}.brand-title{font-size:2rem}[data-testid="stAudioInput"] button{width:100px!important;height:100px!important;min-height:100px!important;max-width:100px!important}}
    </style>""", unsafe_allow_html=True)
