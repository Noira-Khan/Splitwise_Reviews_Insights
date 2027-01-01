"""Put public barrier counts next to survey Q6 reasons a balance stayed open.

  python compare_public_survey.py
  python compare_public_survey.py responses.csv

Writes compare_public_survey.html when both tagged public items and a local survey CSV exist.
If responses.csv is missing, print a skip message and do not invent survey data.
"""
import csv
import html
import json
import os
import re
import sys
from collections import Counter

# Survey Q6 wording mapped to the public codebook barrier with the same meaning.
Q6_TO_BARRIER = {
    "awkward to ask": "social_awkwardness",
    "unsure the balance is right": "doubt_balance_accuracy",
    "waiting for trip or month end": "waiting_for_lump_sum",
    "small amount": "small_amount",
    "forgot": "forgot",
    "disagreement": "split_disagreement",
    "waiting for someone else to go first": "no_one_leads",
    "other": "other",
}


def load_jsonl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def find_responses(cli_path=None):
    candidates = []
    if cli_path:
        candidates.append(cli_path)
    candidates.extend(["responses.csv", os.path.join("..", "responses.csv")])
    for p in candidates:
        if p and os.path.exists(p):
            return p
    return None


def qcol(fieldnames, n):
    for c in fieldnames:
        if re.match(rf"^\s*Q{n}[ab]?\b", str(c), re.I):
            return c
    return None


def map_reason(text):
    key = re.sub(r"\s+", " ", str(text or "").strip().lower())
    if key in Q6_TO_BARRIER:
        return Q6_TO_BARRIER[key]
    for label, barrier in Q6_TO_BARRIER.items():
        if label in key:
            return barrier
    return "unmapped"


def public_barriers():
    if not os.path.exists("tagged.jsonl"):
        return None, None, None
    tagged = [
        t for t in load_jsonl("tagged.jsonl")
        if not t.get("needs_hand_review") and t.get("about_shared_expense") is True
    ]
    counts = Counter()
    for t in tagged:
        for b in set(t.get("barriers") or []):
            counts[b] += 1
    return tagged, counts, len(tagged)


def survey_q6(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fields = reader.fieldnames or []
    q1 = qcol(fields, 1)
    q4 = qcol(fields, 4)
    q6 = qcol(fields, 6)
    if not q6:
        return None, None, "Q6 column not found in the survey CSV."
    eligible = rows
    if q1:
        eligible = [r for r in rows if str(r.get(q1, "")).strip().lower().startswith("y")]
    open_rows = eligible
    if q4:
        open_rows = [r for r in eligible if "fully settled" not in str(r.get(q4, "")).strip().lower()]
    reasons = Counter()
    mapped = Counter()
    answered = 0
    for r in open_rows:
        val = str(r.get(q6, "")).strip()
        if not val:
            continue
        answered += 1
        reasons[val] += 1
        mapped[map_reason(val)] += 1
    return {
        "eligible": len(eligible),
        "open": len(open_rows),
        "answered": answered,
        "reasons": reasons,
        "mapped": mapped,
    }, q6, None


def write_html(public_n, public_counts, survey, survey_path):
    barriers = sorted(set(public_counts) | set(Q6_TO_BARRIER.values()) | set(survey["mapped"]))
    rows = [
        "<!doctype html><meta charset=utf-8><title>Public posts vs survey Q6</title>",
        "<style>body{font:16px/1.5 system-ui;max-width:980px;margin:2rem auto;padding:0 1rem}"
        "table{border-collapse:collapse;width:100%;margin:.5rem 0 1.5rem}"
        "td,th{border:1px solid #bbb;padding:5px 8px;text-align:left}"
        ".note{background:#fff6d6;padding:.6rem 1rem;border-left:4px solid #b88a00}</style>",
        "<h1>Public barriers next to survey Q6</h1>",
        "<div class=note>Public posts over-represent complaints and cannot see quiet settlements. "
        "Survey Q6 asks people whose balance stayed open for the main reason. Counts below are from local files only.</div>",
        f"<p>Public kept items: {public_n}. Survey file: {html.escape(survey_path)}. "
        f"Eligible survey rows: {survey['eligible']}. Open balances: {survey['open']}. "
        f"Q6 answers: {survey['answered']}.</p>",
        "<h2>Survey Q6 reasons</h2><table><tr><th>Q6 reason</th><th>Count</th><th>Mapped barrier</th></tr>",
    ]
    for reason, n in survey["reasons"].most_common():
        rows.append(
            f"<tr><td>{html.escape(reason)}</td><td>{n}</td><td>{html.escape(map_reason(reason))}</td></tr>"
        )
    rows.append("</table>")
    rows.append(
        "<h2>Side by side</h2><table><tr><th>Barrier</th><th>Public kept items</th>"
        "<th>Public share</th><th>Survey Q6 mapped count</th><th>Survey Q6 share of answers</th></tr>"
    )
    for b in barriers:
        pc = public_counts[b]
        sc = survey["mapped"][b]
        rows.append(
            f"<tr><td>{html.escape(b)}</td>"
            f"<td>{pc}</td><td>{100 * pc / max(1, public_n):.0f}%</td>"
            f"<td>{sc}</td><td>{100 * sc / max(1, survey['answered']):.0f}%</td></tr>"
        )
    rows.append("</table>")
    if survey["mapped"]["unmapped"]:
        rows.append(f"<p>Unmapped Q6 answers: {survey['mapped']['unmapped']}.</p>")
    open("compare_public_survey.html", "w", encoding="utf-8").write("\n".join(rows))
    print("wrote compare_public_survey.html")


def main():
    cli = sys.argv[1] if len(sys.argv) > 1 else None
    survey_path = find_responses(cli)
    if not survey_path:
        print("SKIP: responses.csv is missing. Public vs survey comparison was not run. Do not invent survey data.")
        return
    tagged, public_counts, public_n = public_barriers()
    if tagged is None:
        print("SKIP: tagged.jsonl is missing. Tag public items before comparing with the survey.")
        return
    survey, q6, err = survey_q6(survey_path)
    if err:
        print("SKIP:", err)
        return
    write_html(public_n, public_counts, survey, survey_path)


if __name__ == "__main__":
    main()
