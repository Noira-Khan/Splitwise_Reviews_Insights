"""Keep only items the engine tagged as about a shared expense.

  python filter_relevant.py
  python filter_relevant.py tagged.jsonl items_raw.jsonl items.jsonl
  python filter_relevant.py --help

Writes items.jsonl for analysis. items_raw.jsonl stays as the wide collect.
Items sent to hand review are left out of the kept set.
"""
import json
import sys
from collections import Counter


def load(path):
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def main(tagged_p="tagged.jsonl", raw_p="items_raw.jsonl", out_p="items.jsonl"):
    tagged = {t["id"]: t for t in load(tagged_p)}
    raw = load(raw_p)
    kept = []
    dropped = 0
    review = 0
    for item in raw:
        tag = tagged.get(item["id"])
        if not tag or tag.get("needs_hand_review"):
            review += 1
            continue
        if tag.get("about_shared_expense") is True:
            kept.append(item)
        else:
            dropped += 1
    with open(out_p, "w", encoding="utf-8") as f:
        for item in kept:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    print(f"raw {len(raw)}; kept {len(kept)}; dropped as not about a shared expense {dropped}; hand review or untagged {review}")
    print("kept by source:", dict(Counter(i["source_type"] for i in kept)))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help"):
        print(__doc__.strip())
        sys.exit(0)
    main(*(args or ["tagged.jsonl", "items_raw.jsonl", "items.jsonl"]))
