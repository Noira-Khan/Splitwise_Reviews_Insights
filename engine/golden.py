"""Golden set: hand-label 20 items, then compare with the engine.

  python golden.py sample    -> golden_labeller.html  (open in a browser, label all 20, click Download)
  python golden.py compare   -> golden_report.html    (needs golden_labels.json and tagged.jsonl)

Label BEFORE looking at the engine output. The labeller never shows the engine's tags.
Samples from items_raw.jsonl when that file exists, so relevance can be checked.
"""
import html
import json
import os
import random
import re
import sys
from collections import defaultdict

SCHEMA = json.load(open("schema.json"))["properties"]["results"]["items"]["properties"]
SINGLE = ["group_type", "journey_stage", "settle_channel", "role"]
BOOLS = ["about_shared_expense", "is_complaint"]
OTHER_FIELDS = SINGLE + ["barriers"] + ["is_complaint"]
FIELDS = ["about_shared_expense"] + OTHER_FIELDS
FOREIGN_CURRENCY = re.compile(
    r"\$|\busd\b|\beur\b|euros?|£|\bgbp\b|dollars?|\bcad\b|\baud\b|\bpounds?\b|€",
    re.I,
)
OTHER_APP = re.compile(
    r"\b(venmo|paypal|zelle|tricount|splid|splitster|splittr|revolut|phonepe|"
    r"gpay|google pay|paytm|cash app|plaid)\b|"
    r"\bsettle up app\b|try settle up|using settle up|compared to settle up",
    re.I,
)


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def source_items():
    if os.path.exists("items_raw.jsonl"):
        return load("items_raw.jsonl")
    return load("items.jsonl")


def clean_labeller_text(text):
    text = text or ""
    text = re.sub(r"(?i)\bedit(?:ed)?\s*:\s*", "", text)
    text = re.sub(r"(?i)\bedited-\s*", "", text)
    text = re.sub(r"(?i)\bold\s*:\s*", "", text)
    return re.sub(r"\s+", " ", text).strip()


def source_label(item):
    if item.get("source_type") == "blog":
        return "blog review"
    return "Play Store review"


def eligible_for_labeller(item):
    text = item.get("text") or ""
    where = (item.get("where") or "").lower()
    if item.get("source_type") != "play_review":
        return False
    if where and "splitwise" not in where:
        return False
    if FOREIGN_CURRENCY.search(text) or OTHER_APP.search(text):
        return False
    return True


def sample():
    items = [it for it in source_items() if eligible_for_labeller(it)]
    if len(items) < 20:
        raise SystemExit(f"Need 20 eligible Splitwise reviews with no foreign currency or other app; found {len(items)}")
    random.seed(7)
    random.shuffle(items)
    pick = []
    for raw in items[:20]:
        row = dict(raw)
        row["text"] = clean_labeller_text(row.get("text"))
        row["source_label"] = source_label(row)
        pick.append(row)
    json.dump(
        [{"id": p["id"], "source_type": p["source_type"], "text": p["text"]} for p in pick],
        open("golden_items.json", "w", encoding="utf-8"),
        ensure_ascii=False,
        indent=1,
    )
    options = {f: SCHEMA[f]["enum"] for f in SINGLE}
    options["barriers"] = SCHEMA["barriers"]["items"]["enum"]
    page = LABELLER.replace("__ITEMS__", json.dumps(pick, ensure_ascii=False)).replace("__OPTIONS__", json.dumps(options))
    open("golden_labeller.html", "w", encoding="utf-8").write(page)
    print("wrote golden_labeller.html with", len(pick), "items from",
          "items_raw.jsonl" if os.path.exists("items_raw.jsonl") else "items.jsonl",
          ". Open it in a browser. Label about_shared_expense before the other fields.")


def _norm(field, value):
    if field == "barriers":
        return sorted(value or [])
    if field in BOOLS:
        return bool(value)
    return value


def compare():
    if not os.path.exists("golden_labels.json"):
        print("golden_labels.json is missing. Label the 20 items by hand first. Do not invent labels.")
        return
    if not os.path.exists("tagged.jsonl"):
        print("tagged.jsonl is missing. Tag items_raw.jsonl before comparing.")
        return
    gold = {g["id"]: g for g in json.load(open("golden_labels.json", encoding="utf-8"))}
    tagged = {t["id"]: t for t in load("tagged.jsonl")}
    texts = {g["id"]: g.get("text", "") for g in gold.values()}
    agree = defaultdict(lambda: [0, 0])
    rows = []
    for iid, g in gold.items():
        t = tagged.get(iid)
        if not t or t.get("needs_hand_review"):
            rows.append((iid, "NOT TAGGED", "", "", texts.get(iid, "")))
            continue
        # Relevance first: every tagged golden item is scored on about_shared_expense.
        if "about_shared_expense" in g:
            gv, tv = _norm("about_shared_expense", g.get("about_shared_expense")), _norm(
                "about_shared_expense", t.get("about_shared_expense")
            )
            ok = gv == tv
            agree["about_shared_expense"][0] += ok
            agree["about_shared_expense"][1] += 1
            if not ok:
                rows.append((iid, "about_shared_expense", gv, tv, texts.get(iid, "")))
        # Other fields only when the hand label says the item is about a shared expense.
        if g.get("about_shared_expense") is not True:
            continue
        for f in OTHER_FIELDS:
            gv, tv = _norm(f, g.get(f)), _norm(f, t.get(f))
            ok = gv == tv
            agree[f][0] += ok
            agree[f][1] += 1
            if not ok:
                rows.append((iid, f, gv, tv, texts.get(iid, "")))
    out = [
        "<meta charset=utf-8><style>body{font:16px/1.5 system-ui;max-width:980px;margin:2rem auto;padding:0 1rem}"
        "td,th{border:1px solid #bbb;padding:6px;vertical-align:top}table{border-collapse:collapse;width:100%}</style>",
        "<h1>Golden set: engine vs hand labels</h1>",
        "<p>Relevance is compared first. Other fields are compared only on items the labeller marked about_shared_expense.</p>",
        "<h2>1. Relevance</h2><table><tr><th>Field</th><th>Agreement</th><th>Items</th></tr>",
    ]
    ok, n = agree["about_shared_expense"]
    out.append(f"<tr><td>about_shared_expense</td><td>{(100 * ok / n if n else 0):.0f}%</td><td>{ok}/{n}</td></tr></table>")
    out.append("<h2>2. Other fields</h2><table><tr><th>Field</th><th>Agreement</th><th>Items</th></tr>")
    tot_ok = ok
    tot_n = n
    for f in OTHER_FIELDS:
        fok, fn = agree[f]
        tot_ok += fok
        tot_n += fn
        out.append(f"<tr><td>{f}</td><td>{(100 * fok / fn if fn else 0):.0f}%</td><td>{fok}/{fn}</td></tr>")
    out.append(
        f"<tr><th>Overall</th><th>{(100 * tot_ok / tot_n if tot_n else 0):.0f}%</th>"
        f"<th>{tot_ok}/{tot_n}</th></tr></table>"
    )
    out.append(
        "<h2>Where the engine disagreed</h2><table><tr><th>Item</th><th>Field</th>"
        "<th>You</th><th>Engine</th><th>Text</th></tr>"
    )
    for iid, f, gv, tv, tx in rows:
        out.append(
            f"<tr><td>{iid}</td><td>{f}</td><td>{html.escape(str(gv))}</td>"
            f"<td>{html.escape(str(tv))}</td><td>{html.escape(tx[:300])}</td></tr>"
        )
    out.append("</table>")
    open("golden_report.html", "w", encoding="utf-8").write("\n".join(out))
    print(f"relevance agreement {100 * ok / max(1, n):.0f}% ({ok}/{n})")
    print(f"overall agreement {100 * tot_ok / max(1, tot_n):.0f}%  -> golden_report.html")


LABELLER = r"""<!doctype html><meta charset=utf-8><title>Golden set labeller</title>
<style>body{font:16px/1.5 system-ui;max-width:860px;margin:1.5rem auto;padding:0 1rem}
.card{border:1px solid #999;border-radius:8px;padding:1rem;margin:1rem 0}
.txt{background:#f3f3f3;padding:.7rem;border-radius:6px;white-space:pre-wrap}
label{display:inline-block;margin:.2rem .8rem .2rem 0}select{font-size:16px}
button{font-size:16px;padding:.5rem 1rem}#bar{position:sticky;top:0;background:#fff;padding:.5rem 0;border-bottom:1px solid #ccc}
.hint{color:#444;font-size:14px}</style>
<div id=bar><b id=prog></b> <button onclick=dl()>Download golden_labels.json</button></div>
<p>Label by hand. This page never shows AI tags. These 20 reviews are Splitwise only. Reviews that name another currency than INR, or another app than Splitwise, are left out.</p>
<p class=hint>First mark whether the review is about a shared expense. Then tag journey, settle channel, role, and barriers. Use only what the text says. If a field is silent, keep the default.</p>
<div id=root></div>
<script>
const ITEMS=__ITEMS__, OPT=__OPTIONS__, SINGLE=["group_type","journey_stage","settle_channel","role"];
const LABELS={
  group_type:"Group type",
  journey_stage:"Journey, including once onboard",
  settle_channel:"How they settle",
  role:"Who speaks",
  why_add:"once onboard / adding the expense",
  between_add_and_settle:"balance still open",
  settling:"settling now",
  after_settling:"after settling",
  none:"not stated",
  social_awkwardness:"awkward to ask money back",
  tool_friction:"tool friction (wait, ad, paywall, confusing UI)",
  doubt_balance_accuracy:"doubt the balance",
  paid_outside_not_recorded:"paid outside, not recorded",
  member_not_on_app:"member not on Splitwise",
  request_not_noticed:"request not noticed"
};
let L=JSON.parse(localStorage.getItem("golden_splitwise_v2")||"{}");
function save(){localStorage.setItem("golden_splitwise_v2",JSON.stringify(L));prog()}
function prog(){const d=ITEMS.filter(i=>L[i.id]&&L[i.id].done).length;document.getElementById("prog").textContent=d+" / "+ITEMS.length+" labelled"}
function esc(s){return s.replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]))}
function set(id,f,v){L[id]=L[id]||{};L[id][f]=v;save()}
function bar(id,b,on){L[id]=L[id]||{barriers:[]};const a=L[id].barriers||[];L[id].barriers=on?[...new Set([...a,b])]:a.filter(x=>x!=b);save()}
function dn(id,c){L[id]=L[id]||{};L[id].done=c;save()}
function optLabel(f,o){return LABELS[o]||o}
const root=document.getElementById("root");
ITEMS.forEach((it,n)=>{
  const l=L[it.id]||{};
  const rel=l.about_shared_expense;
  let h=`<div class=card><b>${n+1}. ${esc(it.source_label|| (it.source_type==='blog'?'blog review':'Play Store review'))}</b><div class=txt>${esc(it.text)}</div>`;
  h+=`<div><label>About a shared Splitwise expense? <select onchange="set('${it.id}','about_shared_expense',this.value===''?'':this.value==='true')">`+
     `<option value="" ${rel===undefined||rel===''?'selected':''}>choose</option>`+
     `<option value="true" ${rel===true?'selected':''}>yes</option>`+
     `<option value="false" ${rel===false?'selected':''}>no</option></select></label></div>`;
  SINGLE.forEach(f=>{h+=`<label>${LABELS[f]||f}: <select onchange="set('${it.id}','${f}',this.value)">`+OPT[f].map(o=>`<option value="${o}" ${(l[f]||(f=='group_type'||f=='role'||f=='settle_channel'?'unclear':f=='journey_stage'?'none':''))==o?'selected':''}>${optLabel(f,o)}</option>`).join("")+`</select></label>`});
  h+=`<div><b>Barriers named in the review</b><div class=hint>Tick only reasons the text gives. Limit to add expense counts as tool friction.</div>`+
     OPT.barriers.map(b=>`<label><input type=checkbox ${(l.barriers||[]).includes(b)?'checked':''} onchange="bar('${it.id}','${b}',this.checked)"> ${LABELS[b]||b}</label>`).join("")+
     `</div>`;
  h+=`<div><label><input type=checkbox ${l.limit_to_add?'checked':''} onchange="limitAdd('${it.id}',this.checked,this)"> limit to add expense</label></div>`;
  h+=`<label><input type=checkbox ${l.is_complaint?'checked':''} onchange="set('${it.id}','is_complaint',this.checked)"> mainly a complaint</label>`;
  h+=`<div><label><input type=checkbox ${l.done?'checked':''} onchange="dn('${it.id}',this.checked)"> <b>Done with this item</b></label></div></div>`;
  root.insertAdjacentHTML("beforeend",h);
});
function limitAdd(id,on,el){
  L[id]=L[id]||{barriers:[]};
  L[id].limit_to_add=on;
  const a=L[id].barriers||[];
  L[id].barriers=on?[...new Set([...a,"tool_friction"])]:a;
  save();
  if(on){
    const card=el.closest(".card");
    const boxes=card?card.querySelectorAll("input[type=checkbox]"):[];
    boxes.forEach(b=>{if(b.parentNode&&b.parentNode.textContent.includes("tool friction")) b.checked=true});
  }
}
function dl(){
  const missing=ITEMS.filter(it=>L[it.id]==null||L[it.id].about_shared_expense===undefined||L[it.id].about_shared_expense==='');
  if(missing.length){alert("Mark whether each review is about a shared Splitwise expense before download.");return}
  const out=ITEMS.map(it=>{const l=L[it.id]||{};let barriers=l.barriers||[];
    if(l.limit_to_add) barriers=[...new Set([...barriers,"tool_friction"])];
    const o={id:it.id,text:it.text,about_shared_expense:l.about_shared_expense===true,barriers:barriers,is_complaint:!!l.is_complaint};
    SINGLE.forEach(f=>{o[f]=l[f]||(f=='group_type'||f=='role'||f=='settle_channel'?'unclear':'none')});
    if(!l.journey_stage)o.journey_stage='none';return o});
  const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,1)],{type:"application/json"}));a.download="golden_labels.json";a.click()}
prog();
</script>"""

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("sample", "compare"):
        print("usage: python golden.py sample|compare")
        sys.exit(1)
    {"sample": sample, "compare": compare}[sys.argv[1]]()
