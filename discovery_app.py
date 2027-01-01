"""Splitwise discovery engine. Separate from the Settle-Up Brief MVP."""
import html
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict

import pandas as pd
import streamlit as st

from ui_theme import apply_theme, card_close, card_open, footer, hero, metrics, section, topbar

ROOT = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(ROOT, "engine")
if ENGINE not in sys.path:
    sys.path.insert(0, ENGINE)
SURVEY_XLSX = os.path.join(ENGINE, "Survey responses.xlsx")
SURVEY_AGGREGATES = os.path.join(ENGINE, "survey_aggregates.json")
GOLDEN_SUMMARY = os.path.join(ENGINE, "golden_summary.json")
EVIDENCE_LOG = os.path.join(ENGINE, "evidence_log.md")
DRAFT_CORRECTIONS = os.path.join(ENGINE, "draft_corrections.md")

GOLDEN_FIELDS = [
    "about_shared_expense",
    "group_type",
    "journey_stage",
    "settle_channel",
    "role",
    "barriers",
    "is_complaint",
]

# Survey Q9 wording mapped to the public codebook barrier with the same meaning.
Q9_TO_BARRIER = {
    "awkward to ask": "social_awkwardness",
    "unsure the balance is right": "doubt_balance_accuracy",
    "waiting for trip or month end": "waiting_for_lump_sum",
    "small amount": "small_amount",
    "forgot": "forgot",
    "disagreement": "split_disagreement",
    "waiting for someone else to go first": "no_one_leads",
    "other": "other",
}
Q2_TO_GROUP = {
    "trip": "trip",
    "flatmates": "flatmates",
    "couple": "couple",
    "colleagues": "colleagues",
    "family": "family",
    "friends": "friends_other",
}
Q4_TO_ROLE = {
    "i paid all": "payer",
    "i paid part": "both",
    "someone else paid": "owes",
}

PII_PATTERNS = [
    (re.compile(r"\b[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}\b", re.I), "[redacted email]"),
    (re.compile(r"\b[\w.\-]{2,}@[a-zA-Z]{2,}\b"), "[redacted UPI or handle]"),
    (re.compile(r"(?:\+91[\s\-]?)?[6-9]\d{9}\b"), "[redacted phone]"),
    (re.compile(r"\b\d{10,18}\b"), "[redacted number]"),
    (re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b"), "[redacted bank code]"),
]


def load_jsonl(path):
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def golden_sample(items):
    saved = os.path.join(ENGINE, "golden_items.json")
    if os.path.exists(saved):
        wanted = [row["id"] for row in load_json(saved, [])]
        by_id = {it["id"]: it for it in items}
        pick = [by_id[i] for i in wanted if i in by_id]
        if len(pick) == 20:
            return pick
    rng = random.Random(7)
    by = defaultdict(list)
    for it in items:
        by[it["source_type"]].append(it)
    pick = []
    per = max(1, 20 // max(1, len(by)))
    for lst in by.values():
        chunk = list(lst)
        rng.shuffle(chunk)
        pick += chunk[:per]
    rest = [i for i in items if i not in pick]
    rng.shuffle(rest)
    pick += rest[: 20 - len(pick)]
    pick = pick[:20]
    rng.shuffle(pick)
    return pick


def read_text(path):
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def redact_pii(value):
    text = "" if value is None or (isinstance(value, float) and pd.isna(value)) else str(value)
    text = text.strip()
    if not text or text.lower() == "nan":
        return ""
    for pattern, repl in PII_PATTERNS:
        text = pattern.sub(repl, text)
    return text


def cell(row, col):
    if not col:
        return ""
    return redact_pii(row.get(col))


def find_col(columns, prefix):
    for c in columns:
        if str(c).strip().lower().startswith(prefix.lower()):
            return c
    return None


def split_multi(value):
    text = redact_pii(value)
    if not text:
        return []
    return [part.strip() for part in text.split(",") if part.strip()]


def map_q9(reason):
    key = re.sub(r"\s+", " ", str(reason or "").strip().lower())
    if not key:
        return ""
    if key in Q9_TO_BARRIER:
        return Q9_TO_BARRIER[key]
    for label, barrier in Q9_TO_BARRIER.items():
        if label in key:
            return barrier
    return "unmapped"


def map_channels(parts):
    mapped = []
    for part in parts:
        low = part.lower()
        if "in app" in low:
            mapped.append("in_app")
        elif "upi" in low:
            mapped.append("direct_upi")
        elif "cash" in low:
            mapped.append("cash")
        else:
            mapped.append("unmapped")
    return mapped


def map_speed(q7):
    key = str(q7 or "").strip().lower()
    if key in ("same day", "within 7 days"):
        return "within_7_days"
    if key in ("1 to 4 weeks", "over a month"):
        return "slower"
    return "unknown" if not key else "unmapped"


def survey_tags(row, cols):
    q2 = cell(row, cols["q2"])
    q4 = cell(row, cols["q4"])
    q7 = cell(row, cols["q7"])
    q8 = split_multi(row.get(cols["q8"]))
    q9 = cell(row, cols["q9"])
    q11 = split_multi(row.get(cols["q11"]))
    tags = []
    if q2:
        tags.append("group_type=" + Q2_TO_GROUP.get(q2.lower(), "unmapped"))
    if q4:
        tags.append("role=" + Q4_TO_ROLE.get(q4.lower(), "unmapped"))
    tags.append("speed_signal=" + map_speed(q7))
    channels = map_channels(q8)
    if channels:
        tags.append("settle_channel=" + ", ".join(channels))
    if q9:
        tags.append("barrier=" + map_q9(q9))
    if q11:
        said_nothing = all(p.lower() == "nothing" for p in q11)
        tags.append("off_app_talk=" + ("false" if said_nothing else "true"))
    return tags


def survey_from_xlsx():
    if not os.path.exists(SURVEY_XLSX):
        return None
    try:
        df = pd.read_excel(SURVEY_XLSX, sheet_name=0)
    except Exception:
        return None
    if df.empty:
        return None
    columns = list(df.columns)
    cols = {
        "q1": find_col(columns, "Q1."),
        "q2": find_col(columns, "Q2."),
        "q4": find_col(columns, "Q4."),
        "q5": find_col(columns, "Q5."),
        "q6": find_col(columns, "Q6."),
        "q7": find_col(columns, "Q7."),
        "q8": find_col(columns, "Q8."),
        "q9": find_col(columns, "Q9."),
        "q11": find_col(columns, "Q11."),
    }
    if not cols["q1"]:
        return None
    rows = df.to_dict(orient="records")
    eligible = [
        r for r in rows
        if str(r.get(cols["q1"], "")).strip().lower().startswith("y")
    ]
    elig = pd.DataFrame(eligible)
    fully_n = int(elig[cols["q6"]].astype(str).str.strip().str.lower().eq("fully settled").sum()) if cols["q6"] else 0
    in_app = int(elig[cols["q5"]].astype(str).str.strip().eq("In Splitwise App").sum()) if cols["q5"] else 0
    q7_fast = int(elig[cols["q7"]].astype(str).str.strip().isin(["Same day", "Within 7 days"]).sum()) if cols["q7"] else 0
    fully_fast = 0
    if cols["q6"] and cols["q7"]:
        fully_fast = int((
            elig[cols["q6"]].astype(str).str.strip().str.lower().eq("fully settled")
            & elig[cols["q7"]].astype(str).str.strip().isin(["Same day", "Within 7 days"])
        ).sum())
    q7_blank = 0
    if cols["q7"]:
        q7_blank = int(sum(1 for v in elig[cols["q7"]] if pd.isna(v) or str(v).strip() == ""))
    tables = {}
    if cols["q2"]:
        tables["q2_group_type"] = count_table(elig[cols["q2"]]).to_dict(orient="records")
    if cols["q4"]:
        tables["q4_who_paid"] = count_table(elig[cols["q4"]]).to_dict(orient="records")
    if cols["q5"]:
        tables["q5_where_recorded"] = count_table(elig[cols["q5"]]).to_dict(orient="records")
    if cols["q6"]:
        tables["q6_where_it_stands"] = count_table(elig[cols["q6"]]).to_dict(orient="records")
    if cols["q7"]:
        tables["q7_how_long"] = count_table(elig[cols["q7"]]).to_dict(orient="records")
    if cols["q8"]:
        tables["q8_how_money_moved"] = multi_table(elig[cols["q8"]]).to_dict(orient="records")
    if cols["q9"]:
        tables["q9_reason_if_open"] = count_table(elig[cols["q9"]]).to_dict(orient="records")
    if cols["q11"]:
        tables["q11_what_they_said"] = multi_table(elig[cols["q11"]]).to_dict(orient="records")
    return {
        "n": len(rows),
        "eligible_n": len(eligible),
        "q1_no": len(rows) - len(eligible),
        "fully_settled": fully_n,
        "not_fully_settled": len(eligible) - fully_n,
        "recorded_in_splitwise": in_app,
        "q7_same_day_or_within_7_days": q7_fast,
        "fully_settled_and_q7_same_day_or_within_7_days": fully_fast,
        "q7_blank": q7_blank,
        "tables": tables,
        "source": "local survey file",
    }


def load_survey():
    live = survey_from_xlsx()
    if live:
        return live, None
    saved = load_json(SURVEY_AGGREGATES, None)
    if saved:
        return {
            "n": saved.get("responses"),
            "eligible_n": saved.get("eligible"),
            "q1_no": saved.get("q1_no"),
            "fully_settled": saved.get("fully_settled"),
            "not_fully_settled": saved.get("not_fully_settled"),
            "recorded_in_splitwise": saved.get("recorded_in_splitwise"),
            "q7_same_day_or_within_7_days": saved.get("q7_same_day_or_within_7_days"),
            "fully_settled_and_q7_same_day_or_within_7_days": saved.get("fully_settled_and_q7_same_day_or_within_7_days"),
            "q7_blank": saved.get("q7_blank"),
            "tables": saved.get("tables") or {},
            "source": "public aggregates",
        }, None
    return None, "Survey aggregates are missing. Survey findings are not shown."


def count_table(series):
    counts = Counter(redact_pii(v) or "(blank)" for v in series)
    return pd.DataFrame(
        [{"answer": k, "n": v} for k, v in counts.most_common()]
    )


def multi_table(series):
    counts = Counter()
    for v in series:
        parts = split_multi(v)
        if not parts:
            counts["(blank)"] += 1
        else:
            for part in parts:
                counts[part] += 1
    return pd.DataFrame(
        [{"answer": k, "n": v} for k, v in counts.most_common()]
    )


def _norm_golden(field, value):
    if field == "barriers":
        return sorted(value or [])
    if field in ("about_shared_expense", "is_complaint"):
        return bool(value)
    return value


def golden_agreement(labels, tagged_rows):
    gold = {g["id"]: g for g in labels}
    tagged = {t["id"]: t for t in tagged_rows}
    field_ok = {f: [0, 0] for f in GOLDEN_FIELDS}
    present = 0
    for iid, g in gold.items():
        t = tagged.get(iid)
        if not t or t.get("needs_hand_review"):
            continue
        present += 1
        if "about_shared_expense" in g:
            ok = _norm_golden("about_shared_expense", g.get("about_shared_expense")) == _norm_golden(
                "about_shared_expense", t.get("about_shared_expense")
            )
            field_ok["about_shared_expense"][0] += int(ok)
            field_ok["about_shared_expense"][1] += 1
        if g.get("about_shared_expense") is not True:
            continue
        for field in GOLDEN_FIELDS[1:]:
            ok = _norm_golden(field, g.get(field)) == _norm_golden(field, t.get(field))
            field_ok[field][0] += int(ok)
            field_ok[field][1] += 1
    tot_ok = sum(v[0] for v in field_ok.values())
    tot_n = sum(v[1] for v in field_ok.values())
    return {
        "present": present,
        "n_labels": len(gold),
        "fields": field_ok,
        "rel_ok": field_ok["about_shared_expense"][0],
        "rel_n": field_ok["about_shared_expense"][1],
        "tot_ok": tot_ok,
        "tot_n": tot_n,
    }


def pct(ok, n):
    return f"{ok}/{n}" if n else "—"


def tag_line(row):
    barriers = ", ".join(row.get("barriers") or []) or "none"
    return (
        f"about_shared_expense={row.get('about_shared_expense')} · "
        f"group_type={row.get('group_type')} · "
        f"journey_stage={row.get('journey_stage')} · "
        f"settle_channel={row.get('settle_channel')} · "
        f"role={row.get('role')} · "
        f"barriers={barriers} · "
        f"is_complaint={row.get('is_complaint')}"
    )


def render_evidence_log():
    section("Evidence Log")
    card_open()
    st.markdown("**Evidence Log path:** `engine/evidence_log.md`")
    st.caption("Public Evidence Log. Survey rows and golden labels stay off GitHub.")
    if os.path.exists(EVIDENCE_LOG):
        log_text = read_text(EVIDENCE_LOG)
        st.download_button(
            "Download Evidence Log",
            data=log_text,
            file_name="evidence_log.md",
            mime="text/markdown",
            key="download_evidence_log",
        )
        with st.expander("Open Evidence Log text", expanded=False):
            st.markdown(log_text)
    else:
        st.warning("engine/evidence_log.md is missing on this computer.")
    card_close()


def show_count_table(rows):
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


def render_survey(survey, survey_error):
    section("1. Survey")
    card_open()
    if survey_error:
        st.warning(survey_error)
        card_close()
        return
    st.write(
        f"**{survey['n']} survey responses**. "
        f"**{survey['eligible_n']} eligible** (Q1 yes: shared an expense in the last 3 months). "
        f"{survey['q1_no']} answered Q1 no. "
        "Findings below use eligible rows only. Individual survey answers are not shown."
    )
    st.markdown("**Key findings from eligible rows**")
    st.write(
        f"Fully settled today: {survey['fully_settled']} of {survey['eligible_n']}. "
        f"Not fully settled today: {survey['not_fully_settled']} of {survey['eligible_n']}. "
        f"Recorded in Splitwise: {survey['recorded_in_splitwise']} of {survey['eligible_n']}. "
        f"Q7 same day or within 7 days: {survey['q7_same_day_or_within_7_days']} of {survey['eligible_n']}. "
        f"Fully settled and Q7 same day or within 7 days: {survey['fully_settled_and_q7_same_day_or_within_7_days']} of {survey['eligible_n']}."
    )
    st.caption(
        "Self-reported, one recent expense per person. Some Q7 answers are filled even when Q6 is not fully settled. "
        "None of these survey counts is the 7-day settlement rate. Survey rows stay off GitHub."
    )
    tables = survey.get("tables") or {}
    left, right = st.columns(2)
    if tables.get("q2_group_type"):
        left.write("Q2 group type")
        with left:
            show_count_table(tables["q2_group_type"])
    if tables.get("q6_where_it_stands"):
        right.write("Q6 where it stands today")
        with right:
            show_count_table(tables["q6_where_it_stands"])
    left, right = st.columns(2)
    if tables.get("q7_how_long"):
        left.write("Q7 how long settling took")
        with left:
            show_count_table(tables["q7_how_long"])
    if tables.get("q4_who_paid"):
        right.write("Q4 who paid")
        with right:
            show_count_table(tables["q4_who_paid"])
    if tables.get("q5_where_recorded"):
        st.write("Q5 where it was recorded")
        show_count_table(tables["q5_where_recorded"])
    if tables.get("q9_reason_if_open"):
        st.write("Q9 main reason if still open, with mapped barrier tag")
        q9_rows = []
        for row in tables["q9_reason_if_open"]:
            answer = row.get("answer") or "(blank)"
            q9_rows.append({
                "answer": answer,
                "n": row.get("n"),
                "mapped_barrier": "" if answer == "(blank)" else map_q9(answer),
            })
        st.dataframe(pd.DataFrame(q9_rows), hide_index=True, width="stretch")
    if tables.get("q8_how_money_moved"):
        st.write("Q8 how the money moved (tick all that apply)")
        show_count_table(tables["q8_how_money_moved"])
    if tables.get("q11_what_they_said"):
        st.write("Q11 what they said to the group (tick all that apply)")
        show_count_table(tables["q11_what_they_said"])
    card_close()


def public_gold():
    saved = load_json(GOLDEN_SUMMARY, None)
    if not saved:
        return None
    fields = {}
    for field, pair in (saved.get("field_pairs") or {}).items():
        fields[field] = pair
    return {
        "present": saved.get("n_labels") or 0,
        "n_labels": saved.get("n_labels") or 0,
        "fields": fields,
        "rel_ok": saved.get("rel_ok") or 0,
        "rel_n": saved.get("rel_n") or 0,
        "tot_ok": saved.get("tot_ok") or 0,
        "tot_n": saved.get("tot_n") or 0,
    }


def render_golden(golden_labels, golden_items, tagged_by_id, texts_by_id, gold):
    section("2. Golden set")
    card_open()
    items = golden_labels or golden_items
    if not items and not gold:
        st.warning("Golden-set files are missing. Do not invent labels.")
        card_close()
        return
    n_gold = gold["n_labels"] if gold else len(items)
    st.write(
        f"**{n_gold} golden-set reviews** labelled by hand. "
        + (
            f"Relevance: {gold['rel_ok']}/{gold['rel_n']}. Overall: {gold['tot_ok']}/{gold['tot_n']}."
            if gold
            else "Agreement counts are not available yet."
        )
    )
    if gold:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "field": field,
                        "agreement": f"{ok}/{n}",
                        "share": f"{(100 * ok / n):.0f}%" if n else "—",
                    }
                    for field, (ok, n) in gold["fields"].items()
                ]
                + [{
                    "field": "overall",
                    "agreement": f"{gold['tot_ok']}/{gold['tot_n']}",
                    "share": f"{(100 * gold['tot_ok'] / gold['tot_n']):.0f}%" if gold["tot_n"] else "—",
                }]
            ),
            width="stretch",
            hide_index=True,
        )
        st.caption("Three draft corrections from golden mismatches are pending review. Hand labels were not changed.")
    query = st.text_input("Filter golden-set text or tags", key="golden_filter").strip().lower()
    shown = 0
    labels_by_id = {g.get("id"): g for g in golden_labels}
    with st.container(height=560):
        for n, item in enumerate(items, 1):
            iid = item.get("id")
            g = labels_by_id.get(iid) or {}
            text = redact_pii(item.get("text") or g.get("text") or texts_by_id.get(iid) or "")
            engine = tagged_by_id.get(iid) or {}
            engine_tags = tag_line(engine) if engine else "not tagged"
            hand_tags = tag_line(g) if g else ""
            blob = f"{iid} {text} {hand_tags} {engine_tags}".lower()
            if query and query not in blob:
                continue
            shown += 1
            st.markdown(f"**{n}. {html.escape(str(iid))}**")
            st.write(text)
            if g:
                st.caption("Hand labels: " + hand_tags)
            st.caption("Engine tags: " + engine_tags)
            if g and engine:
                mismatches = []
                if "about_shared_expense" in g:
                    if _norm_golden("about_shared_expense", g.get("about_shared_expense")) != _norm_golden(
                        "about_shared_expense", engine.get("about_shared_expense")
                    ):
                        mismatches.append("about_shared_expense")
                if g.get("about_shared_expense") is True:
                    for field in GOLDEN_FIELDS[1:]:
                        if _norm_golden(field, g.get(field)) != _norm_golden(field, engine.get(field)):
                            mismatches.append(field)
                st.write("Match on compared fields." if not mismatches else "Mismatch: " + ", ".join(mismatches))
            st.divider()
    st.write(f"Showing {shown} of {len(items)} golden-set items.")
    report_path = os.path.join(ENGINE, "golden_report.html")
    if os.path.exists(report_path):
        with st.expander("Golden compare report", expanded=False):
            st.html(read_text(report_path))
    if os.path.exists(DRAFT_CORRECTIONS):
        with st.expander("Draft corrections pending review", expanded=False):
            st.markdown(read_text(DRAFT_CORRECTIONS))
    card_close()


def render_try_text():
    section("Try the discovery engine on new text")
    card_open()
    st.write(
        "Paste a public review or note. The engine tags it with the current prompt and schema. "
        "This does not change the saved tagged set."
    )
    sample = st.text_area("New text to tag", height=140, key="try_text")
    if st.button("Tag this text", type="primary"):
        text = (sample or "").strip()
        if len(text) < 20:
            st.error("Paste a few sentences first.")
        else:
            try:
                from tag_items import PROMPT_VERSION, api_key as tag_key, tag_batch
                if not tag_key():
                    st.error("This check needs GROQ_API_KEY in Streamlit secrets or the environment.")
                else:
                    tagged = tag_batch([{"id": "mentor_try", "source_type": "play_review", "text": redact_pii(text)}])
                    row = tagged[0] if tagged else {}
                    if row.get("needs_hand_review"):
                        st.warning("The engine could not tag that text. Try a clearer public review.")
                    else:
                        st.write(redact_pii(text))
                        st.caption("Prompt: " + PROMPT_VERSION)
                        st.caption("Tags: " + tag_line(row))
                        if row.get("evidence"):
                            st.caption("Evidence: " + redact_pii(row.get("evidence")))
                        if row.get("unmet_need"):
                            st.caption("Unmet need: " + redact_pii(row.get("unmet_need")))
            except Exception:
                st.error("Could not tag that text this time. Try again with a shorter public review.")
    card_close()


def render_discovery_output(tagged_ok, ai_kept, texts_by_id):
    section("3. Discovery engine output")
    card_open()
    if not tagged_ok:
        st.info("tagged.jsonl is missing. Discovery engine review text is not available yet.")
        card_close()
        return
    kept_n = len(ai_kept)
    dropped_n = len(tagged_ok) - kept_n
    complaints = sum(1 for t in ai_kept if t.get("is_complaint"))
    st.write(
        f"**{len(tagged_ok)} tagged public reviews**. "
        f"**{kept_n} kept** as about a shared expense. "
        f"{dropped_n} kept out. "
        f"Complaints among kept items: {complaints} of {kept_n}."
    )
    scope = st.radio(
        "Which tagged reviews",
        ["Kept as about a shared expense", "All tagged reviews", "Kept out"],
        horizontal=True,
        key="review_scope",
    )
    query = st.text_input("Filter review text, id, or tags", key="review_filter").strip().lower()
    if scope == "Kept as about a shared expense":
        pool = ai_kept
    elif scope == "Kept out":
        pool = [t for t in tagged_ok if t.get("about_shared_expense") is not True]
    else:
        pool = tagged_ok
    shown_rows = []
    for t in pool:
        text = redact_pii(texts_by_id.get(t.get("id"), ""))
        tags = tag_line(t)
        evidence = redact_pii(t.get("evidence") or "")
        blob = f"{t.get('id')} {text} {tags} {evidence}".lower()
        if query and query not in blob:
            continue
        shown_rows.append((t, text, tags, evidence))
    page_size = st.selectbox("Reviews per page", [25, 50, 100, "all"], index=0, key="review_page_size")
    total_pages = 1 if page_size == "all" else max(1, (len(shown_rows) + int(page_size) - 1) // int(page_size))
    page = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1, key="review_page")
    if page_size == "all":
        page_rows = shown_rows
    else:
        start = (int(page) - 1) * int(page_size)
        page_rows = shown_rows[start:start + int(page_size)]
    st.write(f"Showing {len(page_rows)} of {len(shown_rows)} matching reviews. Tagged pool: {len(pool)}.")
    with st.container(height=620):
        for t, text, tags, evidence in page_rows:
            st.markdown(f"**{html.escape(str(t.get('id')))}** · {html.escape(str(t.get('source_type') or 'play_review'))}")
            st.write(text or "(review text missing from items_raw.jsonl)")
            st.caption("Tags: " + tags)
            if evidence:
                st.caption("Evidence quote: " + evidence)
            if t.get("unmet_need"):
                st.caption("Unmet need: " + redact_pii(t.get("unmet_need")))
            st.divider()
    card_close()


def render_dashboard():
    raw_items = load_jsonl(os.path.join(ENGINE, "items_raw.jsonl"))
    kept_items = load_jsonl(os.path.join(ENGINE, "items.jsonl"))
    tagged = load_jsonl(os.path.join(ENGINE, "tagged.jsonl"))
    golden_labels = load_json(os.path.join(ENGINE, "golden_labels.json"), [])
    golden_items = load_json(os.path.join(ENGINE, "golden_items.json"), [])
    findings_path = os.path.join(ENGINE, "findings.html")
    raw_n = len(raw_items) if raw_items else len(kept_items)
    tagged_ok = [t for t in tagged if not t.get("needs_hand_review")]
    ai_kept = [t for t in tagged_ok if t.get("about_shared_expense") is True]
    kept_n = len(ai_kept) if tagged_ok else len(kept_items)
    dropped_n = (len(tagged_ok) - len(ai_kept)) if tagged_ok else max(0, raw_n - kept_n)
    prompt_versions = sorted({t.get("prompt_version") for t in tagged_ok if t.get("prompt_version")})
    prompt_label = ", ".join(prompt_versions) if prompt_versions else "not tagged yet"
    tagging_complete = raw_n > 0 and len(tagged_ok) == raw_n and len({t["id"] for t in tagged_ok}) == raw_n
    gold = golden_agreement(golden_labels, tagged) if golden_labels and tagged else public_gold()
    complaints = sum(1 for t in ai_kept if t.get("is_complaint")) if ai_kept else 0
    texts_by_id = {it["id"]: it.get("text") or "" for it in (raw_items or kept_items)}
    tagged_by_id = {t["id"]: t for t in tagged_ok}
    survey, survey_error = load_survey()

    survey_n_txt = str(survey["n"]) if survey else "—"
    eligible_txt = str(survey["eligible_n"]) if survey else "—"
    hero(
        "Discovery engine",
        "Paste new text to tag it, then check survey aggregates, the 20-item golden set, and tagged public Splitwise reviews. "
        "Public posts over-represent complaints. Quiet settlements leave no public trace. No survey count is the 7-day settlement rate.",
    )
    metrics(
        [
            ("Survey responses", survey_n_txt, ""),
            ("Eligible survey rows", eligible_txt, "owed"),
            ("Golden set", (gold["n_labels"] if gold else (len(golden_labels) or len(golden_items) or "—")), ""),
            ("Tagged reviews", len(tagged_ok) if tagged_ok else "—", ""),
        ]
    )
    metrics(
        [
            ("Kept reviews", kept_n, "owed"),
            ("Golden relevance", pct(gold["rel_ok"], gold["rel_n"]) if gold else "—", ""),
            ("Golden overall", pct(gold["tot_ok"], gold["tot_n"]) if gold else "—", ""),
            ("Kept complaints", f"{complaints}/{kept_n}" if kept_n else "—", "owe"),
        ]
    )
    render_try_text()
    render_evidence_log()

    section("Completed workflow" if tagging_complete else "How the workflow runs")
    card_open()
    if tagging_complete:
        rel_txt = pct(gold["rel_ok"], gold["rel_n"]) if gold else "see golden report"
        tot_txt = pct(gold["tot_ok"], gold["tot_n"]) if gold else "see golden report"
        findings_txt = "findings.html is written" if os.path.exists(findings_path) else "findings.html is not written yet"
        survey_txt = (
            f"Survey aggregates: {survey['n']} responses, {survey['eligible_n']} eligible. "
            "No survey count is the 7-day settlement rate."
            if survey
            else (survey_error or "Survey aggregates are not available.")
        )
        st.markdown(
            f"""
1. Collected {raw_n} public Splitwise Play Store reviews into `items_raw.jsonl`.
2. Scrubbed links, emails, UPI-like handles and phone numbers. Author names were not stored.
3. Hand-labelled 20 raw items, including `about_shared_expense`, before looking at AI tags.
4. Tagged {len(tagged_ok)} of {raw_n} raw items with prompt `{prompt_label}` and the schema in `engine/schema.json`.
5. Kept {kept_n} items tagged about a shared expense. Kept out {dropped_n} as not about a shared expense.
6. Golden agreement, starting with relevance: {rel_txt}. Overall: {tot_txt}.
7. Counted themes against the 9 brief questions and opportunity areas. {findings_txt}.
8. {survey_txt} Survey rows stay off GitHub.
"""
        )
        st.caption(
            "Three draft golden corrections are still pending review. They have not been applied to tagged.jsonl."
        )
    else:
        st.markdown(
            """
1. Collect public Splitwise Play Store reviews into `items_raw.jsonl`.
2. Scrub links, emails, UPI-like handles and phone numbers. Never store author names.
3. Hand-label 20 raw items, including `about_shared_expense`, before looking at AI tags.
4. Tag each raw item with the current prompt and the schema in `engine/schema.json`.
5. Keep only items tagged about a shared expense, then compare golden agreement, starting with relevance.
6. Count themes against the 9 brief questions and opportunity areas.
7. Read survey aggregates. Survey rows stay off GitHub.
"""
        )
    card_close()

    render_survey(survey, survey_error)
    render_golden(golden_labels, golden_items, tagged_by_id, texts_by_id, gold)
    render_discovery_output(tagged_ok, ai_kept, texts_by_id)

    if os.path.exists(findings_path):
        section("Findings by brief question")
        card_open()
        st.write(
            f"{kept_n} items kept after the shared-expense relevance gate. "
            f"Complaints among kept items: {complaints} of {kept_n}."
            if kept_n
            else "Findings file is present."
        )
        st.html(read_text(findings_path))
        card_close()

    st.caption(
        "Limits: public sources only. No logged-in pages, no app access, no author names. "
        "Survey rows stay off GitHub. Evidence Log: engine/evidence_log.md."
    )


def render_labeller():
    hero(
        "Golden set labeller",
        "Label all 20 items by hand. This page never shows AI tags. Do not look at tagged output first.",
    )
    raw_path = os.path.join(ENGINE, "items_raw.jsonl")
    items_path = raw_path if os.path.exists(raw_path) else os.path.join(ENGINE, "items.jsonl")
    items = load_jsonl(items_path)
    schema = load_json(os.path.join(ENGINE, "schema.json"), {})
    props = (((schema.get("properties") or {}).get("results") or {}).get("items") or {}).get("properties") or {}
    if len(items) < 20:
        st.error("Need at least 20 items in engine/items_raw.jsonl or engine/items.jsonl before labelling.")
        return
    sample = golden_sample(items)
    if "golden" not in st.session_state:
        st.session_state.golden = {}
    for n, it in enumerate(sample, 1):
        with st.expander(f"{n}. {it['source_type']} · {it['id']}", expanded=n == 1):
            st.write(it["text"])
            row = st.session_state.golden.get(it["id"], {})
            rel_choice = row.get("about_shared_expense")
            rel_options = ["choose", "true", "false"]
            rel_index = 1 if rel_choice is True else 2 if rel_choice is False else 0
            about = st.selectbox("about_shared_expense", rel_options, key=f"a-{it['id']}", index=rel_index)
            group_type = st.selectbox("group_type", props["group_type"]["enum"], key=f"g-{it['id']}", index=props["group_type"]["enum"].index(row.get("group_type", "unclear")))
            journey = st.selectbox("journey_stage", props["journey_stage"]["enum"], key=f"j-{it['id']}", index=props["journey_stage"]["enum"].index(row.get("journey_stage", "none")))
            channel = st.selectbox("settle_channel", props["settle_channel"]["enum"], key=f"c-{it['id']}", index=props["settle_channel"]["enum"].index(row.get("settle_channel", "unclear")))
            role = st.selectbox("role", props["role"]["enum"], key=f"r-{it['id']}", index=props["role"]["enum"].index(row.get("role", "unclear")))
            barriers = st.multiselect("barriers", props["barriers"]["items"]["enum"], default=row.get("barriers", []), key=f"b-{it['id']}")
            complaint = st.checkbox("is_complaint", value=bool(row.get("is_complaint")), key=f"k-{it['id']}")
            done = st.checkbox("Done with this item", value=bool(row.get("done")), key=f"d-{it['id']}")
            about_val = True if about == "true" else False if about == "false" else None
            st.session_state.golden[it["id"]] = {
                "id": it["id"],
                "text": it["text"],
                "about_shared_expense": about_val,
                "group_type": group_type,
                "journey_stage": journey,
                "settle_channel": channel,
                "role": role,
                "barriers": barriers,
                "is_complaint": complaint,
                "done": done,
            }
    labelled = [
        st.session_state.golden[i["id"]]
        for i in sample
        if st.session_state.golden.get(i["id"], {}).get("done")
        and st.session_state.golden.get(i["id"], {}).get("about_shared_expense") is not None
    ]
    section("Download")
    card_open()
    st.write(f"{len(labelled)} / 20 labelled")
    payload = []
    for it in sample:
        row = dict(st.session_state.golden.get(it["id"], {}))
        row.pop("done", None)
        payload.append(row)
    st.download_button(
        "Download golden_labels.json",
        data=json.dumps(payload, ensure_ascii=False, indent=1),
        file_name="golden_labels.json",
        mime="application/json",
    )
    card_close()


def main():
    apply_theme("Splitwise discovery engine")
    pages = ["Dashboard"]
    if os.path.exists(os.path.join(ENGINE, "golden_labels.json")):
        pages.append("Golden set labeller")
    pages.append("AI Evidence Log")
    view = st.query_params.get("view", "")
    default_index = pages.index("AI Evidence Log") if view == "evidence" else 0
    page = st.sidebar.radio("Discovery", pages, index=default_index)
    if page == "AI Evidence Log" and view != "evidence":
        st.query_params["view"] = "evidence"
        st.rerun()
    if page != "AI Evidence Log" and view == "evidence":
        del st.query_params["view"]
        st.rerun()
    st.sidebar.caption("This app is the discovery engine only. The MVP runs separately.")
    st.sidebar.markdown("[AI Evidence Log](?view=evidence)")
    if page == "Golden set labeller":
        topbar("Discovery engine", "Try text · survey · golden set · tagged reviews")
        render_labeller()
    elif page == "AI Evidence Log":
        topbar("Discovery engine", "AI Evidence Log")
        render_evidence_log()
    else:
        topbar("Discovery engine", "Try text · survey · golden set · tagged reviews")
        render_dashboard()
    footer()


if __name__ == "__main__":
    main()
