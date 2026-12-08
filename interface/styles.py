"""Streamlit presentation styles."""
import streamlit as st


def apply_styles():
    st.markdown("""<style>
    :root { --orange:#F28C28; --deep:#D96B0B; --paper:#FFF8F0; --ink:#252525; --line:#E8E8E8; }
    .stApp { background:var(--paper); color:var(--ink); }
    .block-container { max-width:1100px; padding-top:1.5rem; }
    h1,h2,h3 { color:var(--ink); letter-spacing:-.03em; }
    .display-card { background:#fff; border:1px solid var(--line); border-top:5px solid var(--orange); border-radius:18px; padding:24px 28px; margin:12px 0 20px; }
    .expression { color:#777; font-size:clamp(1.2rem,3vw,2rem); min-height:2rem; overflow-wrap:anywhere; }
    .result { font-size:clamp(2.6rem,8vw,5rem); font-weight:700; line-height:1.1; color:var(--ink); overflow-wrap:anywhere; }
    div.stButton > button { border-radius:12px; min-height:54px; font-size:1.25rem; font-weight:650; border:1px solid var(--line); background:white; color:var(--ink); transition:.15s; }
    div.stButton > button:hover { border-color:var(--orange); color:var(--deep); }
    div.stButton > button[kind="primary"] { background:var(--orange); border-color:var(--orange); color:white; }
    [data-testid="stMetricValue"] { font-size:1.7rem; }
    @media(max-width:640px) { .block-container{padding-left:1rem;padding-right:1rem;} div.stButton > button{min-height:48px;} }
    </style>""", unsafe_allow_html=True)
