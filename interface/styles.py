"""Exact orange and white styling matching the supplied VoiceCalc AI reference."""
import streamlit as st


def apply_styles():
    st.markdown("""<style>
    :root{--orange:#ff7900;--orange2:#f06c00;--ink:#151a22;--muted:#657184;--line:#f1cfb5}
    .stApp{background:#fff;color:var(--ink)}
    .block-container{max-width:1760px;padding:.7rem 1.25rem 2rem}
    [data-testid="stHeader"]{background:transparent}
    .vc-brand{background:var(--orange);min-height:88px;margin:-.7rem -1.25rem 0;padding:.8rem 1.25rem;display:flex;align-items:center;gap:.7rem;color:white}
    .vc-brand b{display:block;font-size:2.15rem;line-height:1}.vc-brand span{display:block;margin-top:.25rem;font-weight:650}
    .vc-mic{font-size:2.2rem;width:54px;height:54px;border-radius:50%;background:#fff;color:var(--orange);display:flex;align-items:center;justify-content:center}
    [data-testid="stSegmentedControl"]{background:#fff2e8;border:1px solid #ffd3a9;border-radius:11px;padding:.25rem}
    [data-testid="stSegmentedControl"] button{min-height:54px;color:var(--ink);font-weight:750}
    [data-testid="stSegmentedControl"] button[aria-selected="true"]{background:var(--orange)!important;color:white!important}
    button[kind="secondary"]{border:1px solid #f0d6c4!important}
    div[data-testid="stButton"] button{min-height:58px;border-radius:10px;background:white;border:1px solid #f0d6c4;color:var(--ink);font-weight:750;box-shadow:none}
    div[data-testid="stButton"] button[kind="primary"]{background:var(--orange)!important;border:1px solid var(--orange)!important;color:white!important}
    .vc-orange-line{height:6px;background:var(--orange);margin:.45rem 0 .9rem;border-radius:4px}
    .panel-title{font-size:1.15rem;font-weight:800;margin:.1rem 0 .55rem}
    .mic-card{border:1px solid #ffe0c5;border-radius:13px;text-align:center;padding:.75rem .55rem 1rem;margin-bottom:.75rem;min-height:145px}
    .mic-card b{display:block;font-size:1.12rem;margin-top:.15rem}.mic-card small{color:var(--muted)}
    .mic-orb{width:86px;height:86px;margin:0 auto .55rem;border-radius:50%;background:var(--orange);color:white;font-size:2.1rem;display:flex;align-items:center;justify-content:center;box-shadow:0 8px 18px #f0781830}
    [data-testid="stAudioInput"]{border:0;border-radius:12px;background:#fff3e7;padding:.65rem}
    [data-testid="stAudioInput"] button{border-radius:50%!important;background:var(--orange)!important;border:0!important;width:78px!important;height:78px!important}
    [data-testid="stAudioInput"] label{font-weight:750}
    .text-box{border:1px solid #ffe0c5;border-radius:9px;min-height:42px;padding:.6rem;margin-bottom:.5rem;background:#fffaf6}
    [data-testid="stTextInput"] input{min-height:48px;border:1px solid #f1d1b7;border-radius:9px;font-size:1.02rem}
    .vc-screen{width:100%;min-height:260px;border:1px solid #f1d0b5;border-radius:15px;padding:1.05rem 1.15rem;display:flex;flex-direction:column;margin:.25rem 0 .75rem;background:white}
    .expression-line{font-size:1.15rem;font-weight:800}.main-result{text-align:center;font-size:clamp(3.6rem,7.5vw,7rem);font-weight:900;line-height:1.25;letter-spacing:-.06em;flex:1;display:flex;align-items:center;justify-content:center}.main-result small{font-size:.23em;margin-left:.35rem;color:#ff7900;letter-spacing:0}
    .result-detail{display:grid;grid-template-columns:1fr 1fr;gap:.6rem}.calc-detail{border:1px solid #ffe1c8;border-radius:10px;padding:.65rem;background:#fffcf8;font-size:.9rem}.mini-result{border:1px solid #ffcba8;border-radius:10px;background:#fff7ef;padding:.65rem;display:flex;flex-direction:column;justify-content:center}.mini-result span{color:#d76608;font-weight:750}.mini-result b{color:var(--orange);font-size:1.45rem;text-align:center}
    .function-header{background:var(--orange);color:white;border-radius:10px 10px 0 0;padding:.75rem;font-size:1.08rem;font-weight:800}
    [data-testid="stButton"] button:has(p){white-space:pre-line}
    .function-header~div div.stButton>button{justify-content:flex-start;text-align:left!important;min-height:72px;border:1px solid #f1e4da;border-top:0;border-radius:0}
    [data-testid="stExpander"]{border:1px solid #f0d7c1;border-radius:11px}
    .history-header{background:var(--orange);color:white;border-radius:10px 10px 0 0;padding:.75rem 1rem;display:flex;justify-content:space-between;margin-top:.8rem}
    @media(max-width:900px){.block-container{padding:.5rem}.vc-brand b{font-size:1.55rem}.vc-brand{min-height:72px}.vc-screen{min-height:220px}.main-result{font-size:3.2rem}.result-detail{grid-template-columns:1fr}}
    </style>""", unsafe_allow_html=True)
