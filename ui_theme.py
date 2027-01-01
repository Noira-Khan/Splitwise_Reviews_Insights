"""Shared Splitwise-like look for the discovery engine and the Settle-Up Brief MVP.

Independent student prototypes. Not connected to Splitwise.
Colours follow the public Splitwise web app: mint top bar, orange for amounts owed,
mint for amounts owed to you, grey left nav, white ledger.
"""
import html

import streamlit as st

MINT = "#5bc5a7"
MINT_DARK = "#3eaa8c"
ORANGE = "#ff652f"
TEXT = "#333333"
MUTED = "#999999"
LINE = "#eeeeee"
CANVAS = "#ffffff"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@600;700&family=Source+Sans+3:wght@400;600;700&display=swap');
html, body, [data-testid="stAppViewContainer"] {
  background: #f4f4f4 !important;
  color: #333333;
  font-family: "Source Sans 3", "Helvetica Neue", Helvetica, Arial, sans-serif;
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"] { right: 0.6rem; }
.block-container { padding-top: 0.6rem !important; max-width: 1080px; }
[data-testid="stSidebar"] {
  background: #ffffff !important;
  border-right: 1px solid #e6e6e6;
}
[data-testid="stSidebar"] * { color: #666666; }
[data-testid="stSidebar"] [data-testid="stMarkdown"] p { color: #999999; }
.sw-topbar {
  background: #5bc5a7;
  color: #ffffff;
  margin: -0.6rem -5rem 1rem -5rem;
  padding: 10px 5.4rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 42px;
  width: calc(100% + 10rem);
}
.sw-brand {
  font-family: Montserrat, "Source Sans 3", sans-serif;
  font-weight: 700;
  letter-spacing: 0.01em;
  font-size: 1.15rem;
  color: #ffffff;
}
.sw-brand span { font-weight: 600; opacity: 0.92; font-size: 0.92rem; margin-left: 8px; }
.sw-top-note { font-size: 0.82rem; color: #f3fffb; }
.sw-hero {
  background: #ffffff;
  border: 1px solid #e8e8e8;
  box-shadow: 0 1px 2px rgba(0,0,0,0.04);
  padding: 16px 18px 12px;
  margin-bottom: 14px;
}
.sw-hero h1 {
  font-family: Montserrat, "Source Sans 3", sans-serif;
  font-size: 1.45rem;
  margin: 0 0 6px 0;
  color: #333333;
}
.sw-hero p { margin: 0; color: #666666; }
.sw-section {
  background: #eeeeee;
  color: #555555;
  font-weight: 700;
  padding: 10px 14px;
  margin: 16px 0 0 0;
  border: 1px solid #e4e4e4;
  border-bottom: 0;
}
.sw-card {
  background: #ffffff;
  border: 1px solid #e4e4e4;
  padding: 14px 16px;
  margin: 0 0 12px 0;
}
.sw-metric-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 8px 0 14px; }
.sw-metric {
  background: #ffffff;
  border: 1px solid #e4e4e4;
  padding: 12px 12px 10px;
}
.sw-metric .lbl { color: #999999; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; }
.sw-metric .val { font-size: 1.45rem; font-weight: 700; color: #333333; margin-top: 2px; }
.sw-metric.owed .val { color: #5bc5a7; }
.sw-metric.owe .val { color: #ff652f; }
.sw-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 4px;
  border-bottom: 1px solid #f0f0f0;
}
.sw-row:last-child { border-bottom: 0; }
.sw-row .who { font-weight: 700; color: #333333; }
.sw-row .meta { color: #999999; font-size: 0.9rem; }
.sw-amt-owed { color: #5bc5a7; font-weight: 700; white-space: nowrap; }
.sw-amt-owe { color: #ff652f; font-weight: 700; white-space: nowrap; }
.sw-amt-settled { color: #999999; font-weight: 700; white-space: nowrap; }
.sw-flag {
  border-left: 4px solid #ff652f;
  background: #fff6f1;
  padding: 8px 12px;
  margin: 8px 0;
}
.sw-ok {
  border-left: 4px solid #5bc5a7;
  background: #f1faf7;
  padding: 8px 12px;
  margin: 8px 0;
}
.sw-foot { color: #999999; font-size: 0.85rem; margin-top: 18px; }
div.stButton > button[kind="primary"] {
  background: #ff652f !important;
  border: 1px solid rgba(0,0,0,0.08) !important;
  color: #ffffff !important;
  border-radius: 5px !important;
  font-weight: 700 !important;
}
div.stButton > button[kind="secondary"], div.stButton > button {
  border-radius: 5px !important;
}
div.stDownloadButton > button {
  background: #5bc5a7 !important;
  color: #ffffff !important;
  border-radius: 5px !important;
  border: 0 !important;
  font-weight: 700 !important;
}
[data-testid="stMetric"] {
  background: #ffffff;
  border: 1px solid #e4e4e4;
  padding: 8px 10px;
}
@media (max-width: 800px) {
  .sw-metric-row { grid-template-columns: repeat(2, 1fr); }
  .sw-topbar { flex-direction: column; align-items: flex-start; gap: 4px; }
}
</style>
"""


def apply_theme(page_title):
    st.set_page_config(page_title=page_title, layout="wide", initial_sidebar_state="expanded")
    st.markdown(CSS, unsafe_allow_html=True)


def topbar(product, section):
    st.markdown(
        f"""
        <div class="sw-topbar">
          <div class="sw-brand">Splitwise<span>{html.escape(product)}</span></div>
          <div class="sw-top-note">{html.escape(section)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def hero(title, body):
    st.markdown(
        f"""
        <div class="sw-hero">
          <h1>{html.escape(title)}</h1>
          <p>{html.escape(body)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section(title):
    st.markdown(f'<div class="sw-section">{html.escape(title)}</div>', unsafe_allow_html=True)


def card_open():
    st.markdown('<div class="sw-card">', unsafe_allow_html=True)


def card_close():
    st.markdown("</div>", unsafe_allow_html=True)


def metrics(items):
    cells = []
    for label, value, kind in items:
        cells.append(
            f'<div class="sw-metric {html.escape(kind)}"><div class="lbl">{html.escape(str(label))}</div>'
            f'<div class="val">{html.escape(str(value))}</div></div>'
        )
    st.markdown('<div class="sw-metric-row">' + "".join(cells) + "</div>", unsafe_allow_html=True)


def balance_row(name, paise, inr_fn):
    if paise > 0:
        amount = f'<div class="sw-amt-owed">is owed {html.escape(inr_fn(paise))}</div>'
    elif paise < 0:
        amount = f'<div class="sw-amt-owe">owes {html.escape(inr_fn(-paise))}</div>'
    else:
        amount = f'<div class="sw-amt-settled">settled {html.escape(inr_fn(0))}</div>'
    st.markdown(
        f'<div class="sw-row"><div><div class="who">{html.escape(name)}</div>'
        f'<div class="meta">Group balance</div></div>{amount}</div>',
        unsafe_allow_html=True,
    )


def footer():
    st.markdown(
        '<div class="sw-foot">Independent student prototype. Not connected to Splitwise. '
        "No money moves and no one is contacted. Use first names only. "
        "Do not paste UPI IDs, phone numbers, bank details or screenshots.</div>",
        unsafe_allow_html=True,
    )
