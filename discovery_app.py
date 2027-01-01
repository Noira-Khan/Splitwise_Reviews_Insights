"""Splitwise discovery engine. Separate from the Settle-Up Brief MVP."""
import json
import os
import random
from collections import Counter, defaultdict

import pandas as pd
import streamlit as st

from ui_theme import apply_theme, card_close, card_open, footer, hero, metrics, section, topbar

ROOT = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(ROOT, "engine")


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


def local_survey_paths():
    names = [
        os.path.join(ENGINE, "responses.csv"),
        os.path.join(ROOT, "responses.csv"),
        os.path.join(ENGINE, "survey_report.html"),
        os.path.join(ENGINE, "compare_public_survey.html"),
    ]
    return [p for p in names if os.path.exists(p)]


GOLDEN_FIELDS = [
    "about_shared_expense",
    "group_type",
    "journey_stage",
    "settle_channel",
    "role",
    "barriers",
    "is_complaint",
]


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


def render_dashboard():
    raw_items = load_jsonl(os.path.join(ENGINE, "items_raw.jsonl"))
    kept_items = load_jsonl(os.path.join(ENGINE, "items.jsonl"))
    tagged = load_jsonl(os.path.join(ENGINE, "tagged.jsonl"))
    sources = load_json(os.path.join(ENGINE, "sources.json"), {})
    schema = load_json(os.path.join(ENGINE, "schema.json"), {})
    golden_labels = load_json(os.path.join(ENGINE, "golden_labels.json"), [])
    findings_path = os.path.join(ENGINE, "findings.html")
    raw_n = len(raw_items) if raw_items else len(kept_items)
    kept_file_n = len(kept_items)
    tagged_ok = [t for t in tagged if not t.get("needs_hand_review")]
    ai_kept = [t for t in tagged_ok if t.get("about_shared_expense") is True]
    kept_n = len(ai_kept) if tagged_ok else kept_file_n
    dropped_n = (len(tagged_ok) - len(ai_kept)) if tagged_ok else max(0, raw_n - kept_n)
    prompt_versions = sorted({t.get("prompt_version") for t in tagged_ok if t.get("prompt_version")})
    prompt_label = ", ".join(prompt_versions) if prompt_versions else "not tagged yet"
    tagging_complete = raw_n > 0 and len(tagged_ok) == raw_n and len({t["id"] for t in tagged_ok}) == raw_n
    gold = golden_agreement(golden_labels, tagged) if golden_labels and tagged else None
    complaints = sum(1 for t in ai_kept if t.get("is_complaint")) if ai_kept else 0

    hero(
        "Discovery engine",
        "Public Splitwise Play Store reviews, tagged against a fixed codebook, then checked against a 20-item golden set. "
        "Public posts over-represent complaints. Quiet settlements leave no public trace. Survey work is paused.",
    )
    section("Completed workflow" if tagging_complete else "How the workflow runs")
    card_open()
    if tagging_complete:
        rel_txt = pct(gold["rel_ok"], gold["rel_n"]) if gold else "see golden report"
        tot_txt = pct(gold["tot_ok"], gold["tot_n"]) if gold else "see golden report"
        findings_txt = "findings.html is written" if os.path.exists(findings_path) else "findings.html is not written yet"
        st.markdown(
            f"""
1. Collected {raw_n} public Splitwise Play Store reviews into `items_raw.jsonl`.
2. Scrubbed links, emails, UPI-like handles and phone numbers. Author names were not stored.
3. Hand-labelled 20 raw items, including `about_shared_expense`, before looking at AI tags.
4. Tagged {len(tagged_ok)} of {raw_n} raw items with prompt `{prompt_label}` and the schema in `engine/schema.json`.
5. Kept {kept_n} items tagged about a shared expense. Kept out {dropped_n} as not about a shared expense.
6. Golden agreement, starting with relevance: {rel_txt}. Overall: {tot_txt}.
7. Counted themes against the 9 brief questions and opportunity areas. {findings_txt}.
8. Survey work is paused. Survey files stay off GitHub. No survey counts are shown.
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
7. Survey work is paused. If a local CSV is added later, read it for the 7-day settlement rate. Survey files stay off GitHub.
"""
        )
    card_close()

    source_n = len({i.get("source_type") for i in (raw_items or kept_items)}) if (raw_items or kept_items) else 0
    metrics(
        [
            ("Raw items", raw_n, ""),
            ("Kept items", kept_n, "owed"),
            ("Items tagged", len(tagged_ok), ""),
            ("Sources", source_n, ""),
        ]
    )
    metrics(
        [
            ("Golden relevance", pct(gold["rel_ok"], gold["rel_n"]) if gold else "—", ""),
            ("Golden overall", pct(gold["tot_ok"], gold["tot_n"]) if gold else "—", ""),
            ("Kept complaints", f"{complaints}/{kept_n}" if kept_n else "—", "owe"),
            ("Findings", "Ready" if os.path.exists(findings_path) else "Not yet", ""),
        ]
    )

    show_items = raw_items or kept_items
    if show_items:
        section("Raw vs kept items by source")
        card_open()
        raw_counts = Counter(i["source_type"] for i in (raw_items or kept_items))
        kept_counts = Counter(i["source_type"] for i in kept_items)
        st.dataframe(
            pd.DataFrame(
                [
                    {"source": src, "raw": raw_counts[src], "kept_file": kept_counts[src]}
                    for src in sorted(set(raw_counts) | set(kept_counts))
                ]
            ),
            width="stretch",
            hide_index=True,
        )
        card_close()
        section("Sample public items")
        card_open()
        st.dataframe(
            pd.DataFrame(
                [{"id": i["id"], "source": i["source_type"], "text": i["text"][:240]} for i in show_items[:25]]
            ),
            width="stretch",
            hide_index=True,
        )
        card_close()
    else:
        st.info("No items.jsonl or items_raw.jsonl yet. Run setup_and_collect, then push items.jsonl to GitHub before hosting.")

    section("Collect settings")
    card_open()
    st.json({
        "keywords_any": sources.get("keywords_any", []),
        "playstore": sources.get("playstore", {}),
        "min_chars": sources.get("min_chars"),
        "max_chars": sources.get("max_chars"),
    })
    card_close()

    fields = list(((schema.get("properties") or {}).get("results") or {}).get("items", {}).get("properties", {}).keys())
    section("Tag fields")
    card_open()
    st.write(", ".join(fields) if fields else "schema.json is missing.")
    card_close()

    if tagged_ok:
        kept_tags = ai_kept or tagged_ok
        section("Tags")
        card_open()
        left, right = st.columns(2)
        left.write("Group type")
        left.bar_chart(pd.Series(Counter(t.get("group_type") for t in kept_tags)))
        right.write("Settle channel")
        right.bar_chart(pd.Series(Counter(t.get("settle_channel") for t in kept_tags)))
        complaints = sum(1 for t in kept_tags if t.get("is_complaint"))
        st.write(f"Complaints: {complaints} of {len(kept_tags)}. Non-complaints: {len(kept_tags) - complaints}.")
        barriers = Counter()
        for t in kept_tags:
            for b in set(t.get("barriers") or []):
                barriers[b] += 1
        if barriers:
            st.write("Barriers named in tagged items")
            st.bar_chart(pd.Series(barriers))
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "id": t.get("id"),
                        "about_shared_expense": t.get("about_shared_expense"),
                        "group_type": t.get("group_type"),
                        "settle_channel": t.get("settle_channel"),
                        "is_complaint": t.get("is_complaint"),
                        "evidence": t.get("evidence"),
                    }
                    for t in tagged_ok[:40]
                ]
            ),
            width="stretch",
            hide_index=True,
        )
        card_close()
    else:
        st.info("Tagging output is not in this deploy yet. The engine page still shows collection, schema and the labeller.")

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

    golden_report = os.path.join(ENGINE, "golden_report.html")
    golden_labels_path = os.path.join(ENGINE, "golden_labels.json")
    if gold or os.path.exists(golden_report) or os.path.exists(golden_labels_path):
        section("Golden agreement")
        card_open()
        if gold:
            st.write(
                f"{gold['n_labels']} hand labels. {gold['present']} of those ids are in tagged.jsonl. "
                f"Relevance: {gold['rel_ok']}/{gold['rel_n']}. Overall: {gold['tot_ok']}/{gold['tot_n']}."
            )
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
                    + [{"field": "overall", "agreement": f"{gold['tot_ok']}/{gold['tot_n']}", "share": f"{(100 * gold['tot_ok'] / gold['tot_n']):.0f}%" if gold["tot_n"] else "—"}]
                ),
                width="stretch",
                hide_index=True,
            )
            st.caption("Draft corrections from golden mismatches are pending review. Hand labels were not changed.")
        elif os.path.exists(golden_labels_path):
            st.write(f"{len(golden_labels)} hand labels are on this computer.")
            st.write("Tags are not available yet, so agreement cannot be computed.")
        if os.path.exists(golden_report):
            st.html(read_text(golden_report))
        card_close()

    survey_files = local_survey_paths()
    if survey_files:
        section("Survey comparison")
        card_open()
        compare_html = os.path.join(ENGINE, "compare_public_survey.html")
        survey_html = os.path.join(ENGINE, "survey_report.html")
        if os.path.exists(compare_html):
            st.html(read_text(compare_html))
        elif os.path.exists(survey_html):
            st.html(read_text(survey_html))
        else:
            st.write("A local survey CSV is present. Run survey_analysis.py and compare_public_survey.py to build the comparison. Survey answers are not committed.")
        card_close()
    st.caption("Limits: public sources only. No logged-in pages, no app access, no author names. Survey CSVs stay off GitHub.")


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
    topbar("Discovery engine", "Public reviews · golden set · findings")
    page = st.sidebar.radio("Discovery", ["Dashboard", "Golden set labeller"])
    st.sidebar.caption("This app is the discovery engine only. The Settle-Up Brief MVP runs separately.")
    if page == "Golden set labeller":
        render_labeller()
    else:
        render_dashboard()
    footer()


if __name__ == "__main__":
    main()
