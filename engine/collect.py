"""Collect permitted public text about sharing expenses.

Writes items_raw.jsonl after a wide whole-word pass, and copies that
file to items.jsonl until filter_relevant.py keeps only AI-tagged
shared-expense items.

Sources: Splitwise Play Store public reviews (google-play-scraper).
No blogs, Reddit, or YouTube. No logged-in pages, no app access.
Authors are never stored.

Run:  python collect.py
      python collect.py playstore
"""
import hashlib
import json
import os
import re
import sys
import time

CFG = json.load(open("sources.json", encoding="utf-8"))
KEYS = [k.lower() for k in CFG["keywords_any"]]


URL = re.compile(r"https?://\S+|www\.\S+")
EMAIL = re.compile(r"\S+@\S+\.\S+")
UPI = re.compile(r"\b[\w.\-]{2,}@[a-z]{2,}\b", re.I)
HANDLE = re.compile(r"(?<!\w)@\w{2,}")
PHONE = re.compile(r"(?<!\d)(?:\+?\d[\d\s\-]{8,}\d)(?!\d)")


def scrub(text):
    text = URL.sub("", text)
    text = EMAIL.sub("", text)
    text = UPI.sub("", text)
    text = HANDLE.sub("", text)
    text = PHONE.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


def keyword_hit(text, key):
    """Match a keyword as a whole word or phrase. 'owe' must not match 'powered'."""
    return re.search(r"(?<!\w)" + re.escape(key) + r"(?!\w)", text) is not None


def keep(text, keys=None):
    t = text.lower()
    use = keys if keys is not None else KEYS
    return len(text) >= CFG["min_chars"] and any(keyword_hit(t, k) for k in use)


def make(source_type, text, where, date="", keys=None):
    text = scrub(text)[: CFG["max_chars"]]
    if not keep(text, keys=keys):
        return None
    iid = hashlib.sha1((source_type + text[:80]).encode("utf-8")).hexdigest()[:12]
    return {"id": iid, "source_type": source_type, "text": text, "where": where, "date": str(date)}


def playstore():
    from google_play_scraper import reviews, Sort
    c = CFG["playstore"]
    out = []
    cap = int(c.get("max_keep_per_app") or 0)
    sorts = [("relevant", Sort.MOST_RELEVANT, int(c.get("relevant_per_app") or 0)),
             ("newest", Sort.NEWEST, int(c.get("reviews_per_app") or 0))]
    for app in c["apps"]:
        kept = []
        seen = set()
        fetched = 0
        keys = None
        for label, sort, count in sorts:
            if count <= 0:
                continue
            try:
                res, _ = reviews(app["app_id"], lang=c["lang"], country=c["country"], sort=sort, count=count)
            except Exception as e:
                print("playstore", app["name"], label, e)
                continue
            fetched += len(res)
            for rv in res:
                it = make("play_review", rv.get("content", ""), f"playstore:{app['name']}", rv.get("at", ""), keys=keys)
                if not it or it["id"] in seen:
                    continue
                it["rating"] = rv.get("score")
                seen.add(it["id"])
                kept.append(it)
                if cap and len(kept) >= cap:
                    break
            if cap and len(kept) >= cap:
                break
        print(f"playstore {app['name']}: fetched {fetched}, kept {len(kept)}")
        out.extend(kept)
    print("playstore items:", len(out))
    return out


def blogs():
    import requests
    from bs4 import BeautifulSoup
    out = []
    for url in CFG["blogs"]["urls"]:
        try:
            resp = requests.get(url, timeout=20, headers={"User-Agent": "expense-research/0.1"})
            if resp.status_code != 200:
                print("blog", url, "HTTP", resp.status_code)
                continue
            html = resp.text
            soup = BeautifulSoup(html, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()
            paras = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
            chunk = ""
            for para in paras:
                chunk += " " + para
                if len(chunk) > 700:
                    it = make("blog", chunk, url)
                    if it:
                        out.append(it)
                    chunk = ""
            it = make("blog", chunk, url)
            if it:
                out.append(it)
        except Exception as e:
            print("blog", url, e)
    print("blog items:", len(out))
    return out


def manual():
    """Public posts she copies by hand into manual_items.txt (no keys needed).
    One item per block, blocks separated by a line of three dashes. First line of a block:
    play_review or blog. The rest of the block is the pasted text.
    Paste only public text; leave out names and handles."""
    out = []
    if not os.path.exists("manual_items.txt"):
        print("manual: manual_items.txt not found")
        return out
    for block in open("manual_items.txt", encoding="utf-8").read().split("\n---\n"):
        lines = block.strip().split("\n", 1)
        if len(lines) < 2 or lines[0].strip() not in ("play_review", "blog"):
            continue
        it = make(lines[0].strip(), lines[1], "manual")
        if it:
            out.append(it)
    print("manual items:", len(out))
    return out


def keep_golden_items(items):
    """Keep the already labelled golden items in the raw set after a recollect."""
    if not os.path.exists("golden_items.json"):
        return items
    have = {it["id"] for it in items}
    previous = []
    for path in ("items_raw.jsonl", "golden_items.json"):
        if not os.path.exists(path):
            continue
        raw = open(path, encoding="utf-8").read().strip()
        if not raw:
            continue
        if path.endswith(".json"):
            previous.extend(json.loads(raw))
        else:
            previous.extend(json.loads(line) for line in raw.splitlines() if line.strip())
    golden_ids = {g["id"] for g in json.load(open("golden_items.json", encoding="utf-8"))}
    extra = []
    seen = set(have)
    for it in previous:
        iid = it.get("id")
        where = str(it.get("where") or "")
        splitwise_item = where == "playstore:Splitwise"
        if iid in golden_ids and iid not in seen and it.get("text") and splitwise_item:
            extra.append(it)
            seen.add(iid)
    if extra:
        print("kept previous golden items:", len(extra))
    return items + extra


FUNCS = {"playstore": playstore, "blogs": blogs, "manual": manual}

if __name__ == "__main__":
    wanted = sys.argv[1:] or ["playstore"]
    items = []
    for name in wanted:
        try:
            items += FUNCS[name]()
        except Exception as e:
            print(f"SKIPPED {name}: {e}  (missing key or package? the other sources still run)")
    seen, uniq = set(), []
    for it in items:
        if it["id"] not in seen:
            seen.add(it["id"])
            uniq.append(it)
    uniq = keep_golden_items(uniq)
    payload = "".join(json.dumps(it, ensure_ascii=False) + "\n" for it in uniq)
    with open("items_raw.jsonl", "w", encoding="utf-8") as f:
        f.write(payload)
    with open("items.jsonl", "w", encoding="utf-8") as f:
        f.write(payload)
    from collections import Counter
    print("raw unique items:", len(uniq), dict(Counter(i["source_type"] for i in uniq)))
    print("wrote items_raw.jsonl and items.jsonl (wide pass; run filter_relevant.py after tagging)")
