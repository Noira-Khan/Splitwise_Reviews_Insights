"""Turn tagged.jsonl into findings.html: brief questions, complaint-bias split, opportunity ranking.

  python analyze.py          (needs tagged.jsonl; items.jsonl is used only as a fallback id list)
"""
import html
import json
import os
from collections import Counter, defaultdict

STEP = {
    "social_awkwardness": ("Friction to ask or pay cleared", 0.6),
    "doubt_balance_accuracy": ("Balance believed", 1.0),
    "waiting_for_lump_sum": ("Intent to pay now", 0.6),
    "forgot": ("Aware and reminded", 0.3),
    "small_amount": ("Intent to pay now", 0.3),
    "large_amount": ("Intent to pay now", 0.3),
    "split_disagreement": ("Balance believed", 0.6),
    "no_one_leads": ("Friction to ask or pay cleared", 0.6),
    "tool_friction": ("Payment made", 0.3),
    "member_not_on_app": ("Everyone sees the request", 1.0),
    "request_not_noticed": ("Everyone sees the request", 0.6),
    "paid_outside_not_recorded": ("Payment recorded", 1.0),
    "other": ("Other", 0.0),
}


def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def bars(counter, total, color="#1f5fbf"):
    rows = []
    for k, v in counter.most_common():
        pct = 100 * v / total if total else 0
        rows.append(
            f"<tr><td>{html.escape(str(k))}</td><td style='width:55%'>"
            f"<div style='background:{color};height:14px;width:{pct:.0f}%'></div></td>"
            f"<td>{v} ({pct:.0f}%)</td></tr>"
        )
    return "<table>" + "".join(rows) + "</table>"


def split_table(title, field, tagged, non, cmp_):
    all_c = Counter(t.get(field, "unclear") for t in tagged)
    non_c = Counter(t.get(field, "unclear") for t in non)
    cmp_c = Counter(t.get(field, "unclear") for t in cmp_)
    keys = [k for k, _ in all_c.most_common()]
    rows = [
        f"<h3>{html.escape(title)}</h3>",
        "<table><tr><th>Value</th><th>All kept items</th><th>Non-complaints</th><th>Complaints</th></tr>",
    ]
    for k in keys:
        rows.append(
            f"<tr><td>{html.escape(str(k))}</td>"
            f"<td>{all_c[k]} ({100 * all_c[k] / max(1, len(tagged)):.0f}%)</td>"
            f"<td>{non_c[k]} ({100 * non_c[k] / max(1, len(non)):.0f}%)</td>"
            f"<td>{cmp_c[k]} ({100 * cmp_c[k] / max(1, len(cmp_)):.0f}%)</td></tr>"
        )
    rows.append("</table>")
    return "\n".join(rows)


def pick_evidence(items, limit=4):
    """Return 2-4 tagged items that already have an evidence paraphrase."""
    with_text = [t for t in items if (t.get("evidence") or "").strip()]
    confident = [t for t in with_text if not t.get("low_confidence")]
    pool = confident or with_text
    return pool[:limit]


def evidence_list(items, limit=4):
    chosen = pick_evidence(items, limit=limit)
    if not chosen:
        return "<p>No tagged paraphrases for this cut.</p>"
    rows = ["<ul>"]
    for t in chosen:
        rows.append(
            f"<li>{html.escape(t.get('evidence') or '')} "
            f"<i>({html.escape(t.get('id', ''))}, {html.escape(t.get('source_type', ''))})</i></li>"
        )
    rows.append("</ul>")
    return "\n".join(rows)


def relevant(tagged):
    kept = []
    for t in tagged:
        if t.get("needs_hand_review"):
            continue
        if t.get("about_shared_expense") is not True:
            continue
        kept.append(t)
    return kept


def main():
    if not os.path.exists("tagged.jsonl"):
        print("tagged.jsonl is missing. Tag items_raw.jsonl first, then run analyze.py.")
        return
    tagged = relevant(load("tagged.jsonl"))
    n = len(tagged)
    non = [t for t in tagged if not t.get("is_complaint")]
    cmp_ = [t for t in tagged if t.get("is_complaint")]
    out = [
        "<!doctype html><meta charset=utf-8><title>Discovery engine findings</title>",
        "<style>body{font:16px/1.5 system-ui;max-width:1000px;margin:2rem auto;padding:0 1rem}"
        "table{border-collapse:collapse;width:100%;margin:.5rem 0 1.5rem}"
        "td,th{border:1px solid #bbb;padding:5px 8px;vertical-align:top;text-align:left}"
        "h2{margin-top:2rem}.note{background:#fff6d6;padding:.6rem 1rem;border-left:4px solid #b88a00}</style>",
        "<h1>Discovery engine findings</h1>",
    ]
    out.append(
        f"<p>{n} items kept after the shared-expense relevance gate. "
        f"Complaints: {len(cmp_)} ({100 * len(cmp_) / max(1, n):.0f}%). Non-complaints: {len(non)}.</p>"
    )
    out.append(
        "<div class=note>Public posts over-represent complaints. Quiet settlements leave no public trace, "
        "so public data cannot see people who paid and said little. The survey is the check for that gap. "
        "Each brief question below shows count and share for all kept items, then the complaint and "
        "non-complaint split, then 2 to 4 evidence paraphrases with item ids.</div>"
    )
    out.append("<h2>Sources</h2>" + bars(Counter(t.get("source_type", "?") for t in tagged), n))
    lowc = sum(bool(t.get("low_confidence")) for t in tagged)
    out.append(f"<p>Low-confidence tags: {lowc} ({100 * lowc / max(1, n):.0f}%).</p>")

    out.append("<h2>1. Why people add expenses, and what they expect next</h2>")
    out.append(split_table("Why the expense was added", "why_added", tagged, non, cmp_))
    out.append(split_table("What they expected next", "expected_next", tagged, non, cmp_))
    out.append("<h3>Evidence</h3>")
    out.append(evidence_list([t for t in tagged if t.get("why_added") not in (None, "unclear")]))

    out.append("<h2>2. What happens between add and settle</h2>")
    out.append(split_table("Journey stage", "journey_stage", tagged, non, cmp_))
    out.append("<h3>Evidence</h3>")
    between = [t for t in tagged if t.get("journey_stage") == "between_add_and_settle"]
    out.append(evidence_list(between or tagged))

    out.append("<h2>3. Fast vs slow settlement</h2>")
    out.append(split_table("Speed signal", "speed_signal", tagged, non, cmp_))
    out.append("<h3>Evidence</h3>")
    out.append(evidence_list([t for t in tagged if t.get("speed_signal") in ("within_7_days", "slower")]))

    out.append("<h2>4. In-app vs UPI vs cash, and what they do afterwards</h2>")
    out.append(split_table("How people settle", "settle_channel", tagged, non, cmp_))
    out.append(split_table("After settling", "after_settle_action", tagged, non, cmp_))
    out.append("<h3>Evidence</h3>")
    out.append(evidence_list([t for t in tagged if t.get("settle_channel") not in (None, "unclear")]))

    out.append("<h2>5. Who pays first, who settles last, stated role</h2>")
    out.append(split_table("Who speaks", "role", tagged, non, cmp_))
    out.append(split_table("Pays first", "pays_first_role", tagged, non, cmp_))
    out.append(split_table("Settles last", "settles_last_role", tagged, non, cmp_))
    out.append("<h3>Evidence</h3>")
    out.append(evidence_list([
        t for t in tagged
        if t.get("role") not in (None, "unclear")
        or t.get("pays_first_role") not in (None, "none", "unclear")
        or t.get("settles_last_role") not in (None, "none", "unclear")
    ]))

    out.append("<h2>6. What they check, trust, or doubt</h2>")
    out.append(split_table("Trust in balances", "trust_signal", tagged, non, cmp_))
    out.append("<h3>Evidence</h3>")
    out.append(evidence_list([t for t in tagged if t.get("trust_signal") not in (None, "none")]))

    out.append("<h2>7. What they say outside the app</h2>")
    talk = [t for t in tagged if t.get("off_app_talk")]
    talk_non = [t for t in talk if not t.get("is_complaint")]
    talk_cmp = [t for t in talk if t.get("is_complaint")]
    out.append(
        f"<p>{len(talk)} kept items report talk outside the app ({100 * len(talk) / max(1, n):.0f}%). "
        f"Non-complaints: {len(talk_non)} ({100 * len(talk_non) / max(1, len(non)):.0f}% of non-complaints). "
        f"Complaints: {len(talk_cmp)} ({100 * len(talk_cmp) / max(1, len(cmp_)):.0f}% of complaints).</p>"
    )
    out.append("<h3>Evidence</h3>")
    out.append(evidence_list(talk))

    out.append("<h2>8. Cuts by group type, size and amount</h2>")
    out.append(split_table("Group type", "group_type", tagged, non, cmp_))
    out.append(split_table("Group size, only when tagged", "group_size", tagged, non, cmp_))
    out.append(split_table("Amount band, only when tagged", "amount_band", tagged, non, cmp_))
    out.append("<h3>Evidence</h3>")
    out.append(evidence_list([
        t for t in tagged
        if t.get("group_type") not in (None, "unclear")
        or t.get("group_size") not in (None, "unclear")
        or t.get("amount_band") not in (None, "unclear")
    ]))

    out.append("<h2>Why money stays open: all items vs non-complaints</h2>")
    out.append(
        "<div class=note>A barrier that shrinks a lot without the complaints is partly a complaint-bias effect.</div>"
    )
    ball, bnon, bcmp = Counter(), Counter(), Counter()
    for t in tagged:
        for b in set(t.get("barriers") or []):
            ball[b] += 1
    for t in non:
        for b in set(t.get("barriers") or []):
            bnon[b] += 1
    for t in cmp_:
        for b in set(t.get("barriers") or []):
            bcmp[b] += 1
    out.append("<table><tr><th>Barrier</th><th>All kept items</th><th>Non-complaints</th><th>Complaints</th></tr>")
    for b, v in ball.most_common():
        out.append(
            f"<tr><td>{html.escape(b)}</td><td>{v} ({100 * v / max(1, n):.0f}%)</td>"
            f"<td>{bnon[b]} ({100 * bnon[b] / max(1, len(non)):.0f}%)</td>"
            f"<td>{bcmp[b]} ({100 * bcmp[b] / max(1, len(cmp_)):.0f}%)</td></tr>"
        )
    out.append("</table>")

    out.append("<h2>Barriers by group type (counts)</h2>")
    gt = sorted({t.get("group_type", "unclear") for t in tagged})
    cross = defaultdict(Counter)
    for t in tagged:
        for b in set(t.get("barriers") or []):
            cross[b][t.get("group_type", "unclear")] += 1
    out.append("<table><tr><th>Barrier</th>" + "".join(f"<th>{html.escape(str(g))}</th>" for g in gt) + "</tr>")
    for b, _ in ball.most_common():
        out.append(f"<tr><td>{html.escape(b)}</td>" + "".join(f"<td>{cross[b][g]}</td>" for g in gt) + "</tr>")
    out.append("</table>")

    out.append(
        "<h2>Opportunity ranking</h2><div class=note>Scored only on items tagged about_shared_expense. "
        "Score = share of non-complaint kept items with the barrier "
        "x how far the product can move it (assumed weights). Reminders, nudges, incentives and payment changes "
        "are out of bounds, so barriers that only those can fix are weighted low.</div>"
    )
    scored = []
    for b, v in ball.items():
        step, w = STEP.get(b, ("Other", 0))
        share = bnon[b] / max(1, len(non))
        scored.append((share * w, b, step, w, share, v))
    scored.sort(reverse=True)
    out.append(
        "<table><tr><th>Rank</th><th>Barrier</th><th>Metric step blocked</th>"
        "<th>Product influence (assumed)</th><th>Share of non-complaints</th><th>Score</th></tr>"
    )
    for i, (s, b, step, w, share, v) in enumerate(scored, 1):
        out.append(
            f"<tr><td>{i}</td><td>{html.escape(b)}</td><td>{html.escape(step)}</td><td>{w}</td>"
            f"<td>{100 * share:.0f}%</td><td>{s:.3f}</td></tr>"
        )
    out.append("</table>")

    out.append("<h2>9. Unmet needs stated</h2>")
    needs_all = Counter(t.get("unmet_need", "").strip().lower() for t in tagged if (t.get("unmet_need") or "").strip())
    needs_non = Counter(t.get("unmet_need", "").strip().lower() for t in non if (t.get("unmet_need") or "").strip())
    needs_cmp = Counter(t.get("unmet_need", "").strip().lower() for t in cmp_ if (t.get("unmet_need") or "").strip())
    stated = sum(1 for t in tagged if (t.get("unmet_need") or "").strip())
    out.append(
        f"<p>{stated} kept items state an unmet need ({100 * stated / max(1, n):.0f}%). "
        f"Non-complaints: {sum(1 for t in non if (t.get('unmet_need') or '').strip())}. "
        f"Complaints: {sum(1 for t in cmp_ if (t.get('unmet_need') or '').strip())}.</p>"
    )
    out.append("<table><tr><th>Unmet need</th><th>All kept items</th><th>Non-complaints</th><th>Complaints</th></tr>")
    for k, v in needs_all.most_common(40):
        out.append(
            f"<tr><td>{html.escape(k)}</td><td>{v} ({100 * v / max(1, n):.0f}%)</td>"
            f"<td>{needs_non[k]} ({100 * needs_non[k] / max(1, len(non)):.0f}%)</td>"
            f"<td>{needs_cmp[k]} ({100 * needs_cmp[k] / max(1, len(cmp_)):.0f}%)</td></tr>"
        )
    out.append("</table>")
    out.append("<h3>Evidence</h3>")
    out.append(evidence_list([t for t in tagged if (t.get("unmet_need") or "").strip()]))

    out.append("<h2>Evidence by top barrier</h2>")
    for _, b, *_ in scored[:5]:
        out.append(f"<h3>{html.escape(b)}</h3>")
        out.append(evidence_list([t for t in tagged if b in (t.get("barriers") or [])]))
    open("findings.html", "w", encoding="utf-8").write("\n".join(out))
    print("wrote findings.html")


if __name__ == "__main__":
    main()
