"""Streamlit presentation styles for a polished, spacious calculator."""
import streamlit as st


def apply_styles():
    st.markdown("""<style>
    :root {
      --orange: #F28C28;
      --deep: #D96B0B;
      --paper: #DCEBFA;
      --ink: #252525;
      --line: #C8D9EC;
      --screen: #20242B;
      --screen-muted: #BBC1CA;
    }
    .stApp {
      background: linear-gradient(145deg, #EFF6FF 0%, #DCEBFA 55%, #C8DDF5 100%);
      color: var(--ink);
    }
    .block-container {
      max-width: 1320px;
      padding: 2.4rem clamp(1rem, 4vw, 3.5rem) 4rem;
    }
    h1 {
      color: var(--ink);
      font-size: clamp(2.4rem, 5vw, 3.8rem) !important;
      font-weight: 780 !important;
      letter-spacing: -.055em !important;
      margin-bottom: .15rem !important;
    }
    h2, h3 { color: var(--ink); letter-spacing: -.035em; }
    [data-testid="stCaptionContainer"] { color: #4E647A; }

    /* Large voice recorder, control and transcript panel */
    [data-testid="stAudioInput"] {
      min-height: 150px;
    }
    [data-testid="stAudioInput"] > div,
    [data-testid="stAudioInput"] button {
      min-height: 150px !important;
    }
    [data-testid="stAudioInput"] button {
      width: 150px !important;
      height: 150px !important;
      max-width: 150px !important;
      border-radius: 28px !important;
      border: 3px solid #B9CCE2 !important;
      font-size: 1.5rem !important;
    }
    [data-testid="stAudioInput"] button:hover {
      border-color: var(--orange) !important;
      background: #FFF8F0 !important;
    }
    [data-testid="stAudioInput"] label,
    [data-testid="stAudioInput"] p {
      font-size: 1.05rem !important;
    }
    [data-testid="stAudioInput"] + div button,
    .voice-action button {
      min-height: 64px !important;
      font-size: 1.25rem !important;
    }

    /* Spacious, high-contrast calculator screen */
    .display-card {
      box-sizing: border-box;
      width: 100%;
      min-height: clamp(270px, 34vw, 390px);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 1.4rem;
      background: linear-gradient(145deg, #292e37, var(--screen));
      border: 1px solid #343a45;
      border-top: 7px solid var(--orange);
      border-radius: 24px;
      padding: clamp(24px, 4vw, 48px);
      margin: 18px 0 26px;
      box-shadow: 0 18px 45px rgba(37, 70, 112, .16), 0 4px 12px rgba(37, 70, 112, .08);
      overflow: hidden;
    }
    .display-label {
      color: #F7A64E;
      font-size: .82rem;
      font-weight: 750;
      letter-spacing: .16em;
      text-transform: uppercase;
    }
    .display-expression {
      min-height: 2.4rem;
      color: var(--screen-muted);
      font-size: clamp(1.35rem, 3.4vw, 2.5rem);
      font-weight: 450;
      line-height: 1.35;
      overflow-wrap: anywhere;
      text-align: right;
    }
    .display-result {
      color: #fff;
      font-size: clamp(4.5rem, 12vw, 8.5rem);
      font-weight: 760;
      letter-spacing: -.065em;
      line-height: 1.04;
      overflow-wrap: anywhere;
      text-align: right;
    }
    .display-previous {
      color: #9299A5;
      font-size: .92rem;
      text-align: right;
      overflow-wrap: anywhere;
    }

    [data-testid="stTextInput"] input {
      min-height: 3.4rem;
      border-radius: 13px;
      border: 1px solid #B9CCE2;
      background: rgba(255,255,255,.92);
      font-size: 1.25rem;
      padding: .6rem 1rem;
    }
    [data-testid="stTextInput"] input:focus {
      border-color: var(--orange);
      box-shadow: 0 0 0 3px rgba(242,140,40,.16);
    }
    div.stButton > button {
      min-height: clamp(58px, 7vw, 78px);
      border-radius: 15px;
      border: 1px solid var(--line);
      background: rgba(255,255,255,.96);
      color: var(--ink);
      font-size: clamp(1.25rem, 2vw, 1.65rem);
      font-weight: 680;
      box-shadow: 0 3px 8px rgba(37,70,112,.06);
      transition: transform .14s ease, box-shadow .14s ease, border-color .14s ease;
    }
    div.stButton > button:hover {
      transform: translateY(-2px);
      border-color: var(--orange);
      color: var(--deep);
      box-shadow: 0 7px 16px rgba(37,70,112,.12);
    }
    div.stButton > button[kind="primary"] {
      background: linear-gradient(135deg, var(--orange), var(--deep));
      border-color: var(--orange);
      color: white;
      box-shadow: 0 7px 18px rgba(217,107,11,.2);
    }
    [data-testid="stExpander"] {
      border: 1px solid var(--line);
      border-radius: 16px;
      background: rgba(255,255,255,.66);
    }
    [data-testid="stMetricValue"] { font-size: 1.7rem; }
    hr { border-color: rgba(37,70,112,.12); margin: 2rem 0; }

    @media (max-width: 640px) {
      .block-container { padding: 1.35rem .85rem 2.5rem; }
      [data-testid="stAudioInput"] { min-height: 120px; }
      [data-testid="stAudioInput"] > div,
      [data-testid="stAudioInput"] button { min-height: 120px !important; }
      [data-testid="stAudioInput"] button {
        width: 120px !important;
        height: 120px !important;
        max-width: 120px !important;
      }
      .display-card {
        min-height: 245px;
        border-radius: 18px;
        padding: 22px 18px;
        margin: 12px 0 20px;
      }
      .display-result { font-size: clamp(3.8rem, 17vw, 6rem); }
      div.stButton > button { min-height: 56px; border-radius: 12px; }
    }
    </style>""", unsafe_allow_html=True)
