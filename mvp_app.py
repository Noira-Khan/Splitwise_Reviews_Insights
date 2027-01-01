"""Settle-Up Brief MVP. Separate from the discovery engine."""
import html

import pandas as pd
import streamlit as st

from settle_brief import EXAMPLE, api_key, compute, draft_messages, inr, parse_notes
from ui_theme import apply_theme, balance_row, card_close, card_open, footer, hero, section, topbar


def main():
    apply_theme("Settle-Up Brief")
    topbar("Settle-Up Brief", "Paste notes · check balances · copy drafts")
    st.sidebar.markdown("**This group**")
    st.sidebar.caption("Independent MVP. Not the discovery engine.")
    hero(
        "Settle-Up Brief",
        "Paste messy notes or chat lines about what your group spent. You get a clean list, who owes whom, "
        "what to double-check, and drafts you copy and send yourself. Nothing is sent to anyone and no money moves.",
    )
    if not api_key():
        st.warning("Add GROQ_API_KEY in Streamlit secrets before mentors or testers use this page.")

    section("Add notes")
    card_open()
    group = st.selectbox("Group type", ["trip", "flatmates", "colleagues", "couple", "family", "other"])
    me = st.text_input("Your first name in this group", placeholder="Meera")
    tone = st.selectbox("Message style", ["Warm, English", "Casual, Hinglish", "Brief and neutral, English"])
    if st.button("Fill with a made-up example"):
        st.session_state.raw_notes = EXAMPLE
        st.session_state.me_name = "Meera"
    raw = st.text_area("Paste notes or chat lines", value=st.session_state.get("raw_notes", ""), height=180)
    st.caption("Use first names only. Do not paste UPI IDs, phone numbers, bank details or screenshots.")
    clar = st.text_area("Your answers to the questions above (optional)", height=80)
    if st.button("Make my settle-up brief", type="primary"):
        if len(raw.strip()) < 15:
            st.error("Paste a few lines about the expenses first.")
        elif not api_key():
            st.error("This page needs GROQ_API_KEY in Streamlit secrets.")
        else:
            try:
                data = parse_notes(raw.strip(), me or st.session_state.get("me_name", ""), group, clar.strip())
                result = compute(data)
                st.session_state.brief = {"data": data, "result": result, "me": me, "group": group, "tone": tone}
            except Exception:
                st.error("Could not read that text into expenses. Try fewer lines or add the amounts and names more plainly.")
    card_close()

    brief = st.session_state.get("brief")
    if brief:
        data, result = brief["data"], brief["result"]
        blocking = sum(1 for f in data["flags"] if f["blocking"])
        section("Where things stand")
        card_open()
        st.write(
            f"{len(data['expenses'])} expense(s) and {len(data['payments'])} payment(s) found. "
            f"{len(result['used'])} could be counted; {len(result['skipped'])} need your answer first."
        )
        if blocking:
            st.markdown(
                f'<div class="sw-flag">{blocking} question(s) below change the numbers. Treat the amounts as a draft until you answer them.</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="sw-ok">Nothing blocking was found. Still skim the expense list before you send anything.</div>',
                unsafe_allow_html=True,
            )
        card_close()

        section("Check these before you ask anyone")
        card_open()
        if not data["flags"]:
            st.write("No open questions.")
        for flag in data["flags"]:
            kind = "Changes the numbers" if flag["blocking"] else "Worth a look"
            st.markdown(
                f'<div class="sw-flag"><b>{html.escape(kind)} · {html.escape(flag["kind"].replace("_", " "))}</b><br>'
                f'{html.escape(flag["message"])}</div>',
                unsafe_allow_html=True,
            )
            if flag["question"]:
                st.write("Your answer needed: " + flag["question"])
        card_close()

        section("Expenses found")
        card_open()
        st.dataframe(
            pd.DataFrame([
                {
                    "What": e["description"],
                    "Amount": "missing" if e["amount"] is None else inr(int(round(e["amount"] * 100))),
                    "Paid by": e["paid_by"] or "unclear",
                    "Shared by": ", ".join(e["participants"]) or "unclear",
                    "Split": e["split"]["type"],
                    "Sure?": "High" if e["confidence"] >= 0.8 else "Medium" if e["confidence"] >= 0.5 else "Low",
                }
                for e in data["expenses"]
            ]),
            width="stretch",
            hide_index=True,
        )
        if data["payments"]:
            st.write("Payments already made")
            st.dataframe(
                pd.DataFrame([
                    {
                        "From": p["from"],
                        "To": p["to"],
                        "Amount": "missing" if p["amount"] is None else inr(int(round(p["amount"] * 100))),
                        "How": p["channel"],
                    }
                    for p in data["payments"]
                ]),
                width="stretch",
                hide_index=True,
            )
        card_close()

        section("Who owes whom")
        card_open()
        for name in sorted(result["bal"]):
            balance_row(name, result["bal"][name], inr)
        st.write("Fewest payments to settle everything counted so far")
        if not result["plan"]:
            st.write("Nothing to settle based on what could be counted.")
        for p in result["plan"]:
            st.markdown(
                f'<div class="sw-row"><div><div class="who">{html.escape(p["from"])} pays {html.escape(p["to"])}</div>'
                f'<div class="meta">Settle up</div></div>'
                f'<div class="sw-amt-owe">{html.escape(inr(p["amt"]))}</div></div>',
                unsafe_allow_html=True,
            )
        if result["skipped"]:
            st.warning("Not counted yet: " + "; ".join(e["description"] for e in result["skipped"]))
        card_close()

        section("Drafts you can copy and send yourself")
        card_open()
        me_name = brief["me"]
        if not me_name:
            st.write("Add your first name above to get drafts for people who owe you.")
        else:
            try:
                drafts = draft_messages(result["plan"], me_name, brief["group"], brief["tone"])
                if not drafts:
                    st.write("Nobody owes you money based on what could be counted, so there is nothing to draft.")
                for msg in drafts:
                    st.markdown(f"**To {html.escape(str(msg.get('to', '')))}**")
                    st.code(msg["text"])
                st.caption("You send these yourself. This page never contacts anyone.")
            except Exception:
                st.error("Could not draft messages this time. The numbers above are still valid.")
        card_close()
        st.caption(
            "How it works: the AI reads messy text into structured expenses and flags what is unclear. "
            "The sums and the settle-up plan are then worked out by plain code, not by the AI. "
            "This is an independent prototype and is not connected to Splitwise or its app."
        )
    footer()


if __name__ == "__main__":
    main()
