"""Print the numbers the Evidence Log and deck need, as text to paste.

  python evidence_numbers.py
  Needs items_raw.jsonl or items.jsonl. tagged.jsonl, golden_labels.json and responses.csv are used when present.
"""
import csv
import json
import os
import re
from collections import Counter


def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def find_responses():
    for p in ("responses.csv", os.path.join("..", "responses.csv")):
        if os.path.exists(p):
            return p
    return None


def survey_n(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    q1 = None
    if rows:
        for c in rows[0]:
            if re.match(r"^\s*Q1\b", str(c), re.I):
                q1 = c
                break
    if not q1:
        return len(rows), None
    eligible = sum(1 for r in rows if str(r.get(q1, "")).strip().lower().startswith("y"))
    return len(rows), eligible


def main():
    raw_path = "items_raw.jsonl" if os.path.exists("items_raw.jsonl") else "items.jsonl"
    if not os.path.exists(raw_path):
        print("No items_raw.jsonl or items.jsonl. Run collect.py first.")
        raise SystemExit(1)

    raw = load(raw_path)
    print(f"Raw items collected: {len(raw)} from {raw_path}")
    for k, v in Counter(i["source_type"] for i in raw).most_common():
        print(f"  {k}: {v}")

    kept_items = load("items.jsonl") if os.path.exists("items.jsonl") else []
    if os.path.exists("tagged.jsonl"):
        tagged = load("tagged.jsonl")
        bad = [t for t in tagged if t.get("needs_hand_review")]
        ok = [t for t in tagged if not t.get("needs_hand_review")]
        kept = [t for t in ok if t.get("about_shared_expense") is True]
        print(f"AI-kept items (about_shared_expense): {len(kept)}")
        if kept_items:
            print(f"items.jsonl currently holds {len(kept_items)} rows")
        print(f"Items tagged successfully: {len(ok)}; sent to hand review after a failed schema check: {len(bad)}")
        complaints = sum(1 for t in kept if t.get("is_complaint"))
        print(
            f"Complaint share among AI-kept items: {complaints}/{len(kept)} = "
            f"{100 * complaints / max(1, len(kept)):.0f}%"
        )
        print(f"Non-complaints among AI-kept items: {len(kept) - complaints}")
        print(f"Low-confidence tags among successfully tagged items: {sum(bool(t.get('low_confidence')) for t in ok)}")
        print("Prompt versions used:", dict(Counter(t.get("prompt_version", "?") for t in tagged)))
    else:
        tagged = []
        kept = []
        print("tagged.jsonl is missing. AI-kept, tagged counts and complaint share are not available yet.")
        if os.path.exists("items_raw.jsonl") and kept_items and len(kept_items) != len(raw):
            print(f"items.jsonl currently holds {len(kept_items)} rows")

    if os.path.exists("golden_labels.json"):
        gold = {g["id"]: g for g in json.load(open("golden_labels.json", encoding="utf-8"))}
        tg = {t["id"]: t for t in tagged}
        print(f"Golden set: {len(gold)} items labelled by hand")
        if not tagged:
            print("  tagged.jsonl is missing, so golden agreement cannot be computed.")
        else:
            fields = ["about_shared_expense", "group_type", "journey_stage", "settle_channel", "role", "barriers", "is_complaint"]
            tot = n = 0
            rel_ok = rel_n = 0
            for f in fields:
                a = b = 0
                for i, g in gold.items():
                    t = tg.get(i)
                    if not t or t.get("needs_hand_review"):
                        continue
                    if f != "about_shared_expense" and g.get("about_shared_expense") is not True:
                        continue
                    if f == "about_shared_expense" and "about_shared_expense" not in g:
                        continue
                    gv, tv = g.get(f), t.get(f)
                    if f == "barriers":
                        gv, tv = sorted(gv or []), sorted(tv or [])
                    if f in ("about_shared_expense", "is_complaint"):
                        gv, tv = bool(gv), bool(tv)
                    a += gv == tv
                    b += 1
                tot += a
                n += b
                if f == "about_shared_expense":
                    rel_ok, rel_n = a, b
                print(f"  {f}: {a}/{b} = {100 * a / max(1, b):.0f}%")
            print(f"  relevance: {rel_ok}/{rel_n} = {100 * rel_ok / max(1, rel_n):.0f}%")
            print(f"  overall: {tot}/{n} = {100 * tot / max(1, n):.0f}%")
    else:
        print("golden_labels.json is missing. Golden agreement is not available yet. Do not invent labels.")

    resp = find_responses()
    if resp:
        rows, eligible = survey_n(resp)
        print(f"Survey CSV found at {resp}: {rows} rows")
        if eligible is not None:
            print(f"Survey n (Q1 yes, shared an expense in the last 3 months): {eligible}")
    else:
        print("responses.csv is missing. Survey n is not available. Do not invent survey answers.")


if __name__ == "__main__":
    main()
