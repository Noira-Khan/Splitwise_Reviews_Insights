"""Tag public items with the codebook using Groq and a JSON schema.

Usage:
    pip install jsonschema requests
    set GROQ_API_KEY=...
    python tag_items.py items_raw.jsonl tagged.jsonl

items_raw.jsonl: one JSON object per line with keys id, source_type, text.
Do not include author names or any personal identifiers in the items file.
Get a free key at https://console.groq.com/keys
"""
import json
import os
import sys
import time

import requests
from jsonschema import validate, ValidationError

MODEL = "openai/gpt-oss-20b"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODELS_URL = "https://api.groq.com/openai/v1/models"
BATCH = 2
PROMPT_VERSION = "v7-splitwise"
CODEBOOK = (
    "Return JSON {results:[...]} with one object per item. Required keys: "
    "id, source_type, about_shared_expense, group_type, group_size, amount_band, "
    "journey_stage, why_added, expected_next, settle_channel, after_settle_action, "
    "role, pays_first_role, settles_last_role, barriers, trust_signal, speed_signal, "
    "off_app_talk, is_complaint, unmet_need, evidence, low_confidence. "
    "Enums: source_type play_review|reddit|youtube_comment|blog; "
    "group_type trip|flatmates|couple|colleagues|family|friends_other|unclear; "
    "group_size 2|3-4|5-8|9+|unclear; amount_band small|medium|large|unclear; "
    "journey_stage why_add|between_add_and_settle|settling|after_settling|none; "
    "why_added keep_count|request_money|trip_end|unclear; "
    "expected_next settle_soon|wait_for_trip_or_month_end|unclear; "
    "settle_channel in_app|direct_upi|cash|not_settled|unclear; "
    "after_settle_action marked_received|told_the_group|nothing|unclear; "
    "role payer|owes|both|observer|unclear; "
    "pays_first_role/settles_last_role self|someone_else|unclear|none; "
    "barriers social_awkwardness|doubt_balance_accuracy|waiting_for_lump_sum|forgot|"
    "small_amount|large_amount|split_disagreement|no_one_leads|tool_friction|"
    "paid_outside_not_recorded|member_not_on_app|request_not_noticed|other; "
    "trust_signal checks_balance|doubts_balance|trusts_balance|none; "
    "speed_signal within_7_days|slower|unknown. Booleans are true/false."
)

SYSTEM = """You tag public posts about splitting shared expenses with friends, flatmates, colleagues, couples and family in India. The product under study is Splitwise, which people use to keep count of group expenses and settle up. Posts may also mention other split apps, PhonePe, cash or plain UPI; tag what the text says.
For every item, first decide about_shared_expense, then fill each field of the schema using only what the text states.
Rules:
- about_shared_expense is true when the text is about people sharing, splitting, owing or settling a group expense, or about a split-expense feature used for that job. A Splitwise review that talks about adding expenses, groups, balances, settle up, recording a payment, or a daily limit that blocks adding shared expenses is true. A PhonePe review that talks about Split Expense, split groups, split payment requests, a khata or IOU with a friend, or money owed to a friend is true.
- A generic Splitwise login, crash or account review is false unless it is about sharing or settling a group expense. A generic PhonePe, UPI, bank, cashback, personal expense tracker, monthly spend report or app-crash review is false. A product mention, launch note or author bio is false unless the text describes people sharing or settling, or the split-expense feature itself.
- A how-to or calculator example is true when it describes a group expense, who paid, who owes, or how the group settles.
- If about_shared_expense is false, set group_type, group_size, amount_band, settle_channel, role to unclear; journey_stage, why_added, expected_next, after_settle_action, trust_signal to none or unclear as the schema allows; pays_first_role and settles_last_role to none; barriers to []; off_app_talk and is_complaint to false; unmet_need and evidence to empty strings unless the text itself is a complaint about something else, in which case still keep about_shared_expense false and leave the shared-expense fields empty or unclear.
- If the text is silent on a field, use unclear, unknown, none or an empty list. Never guess.
- group_type comes only from a stated relationship or setting, never from tone. Use trip only when the text is about a trip, travel or holiday group. A dinner, friends outing or generic group is friends_other. Do not mark trip only because a sample calculation uses made-up trip names.
- group_size and amount_band only when the text states a size or amount. small is under about 2,000 rupees, medium 2,000 to 10,000, large above 10,000, otherwise unclear.
- why_added is keep_count, request_money or trip_end only when the text says why the expense was added.
- expected_next is settle_soon or wait_for_trip_or_month_end only when the text states that expectation.
- barriers lists only reasons the text gives for money staying unsettled. Do not add a barrier that is only implied by a worked example.
- speed_signal is within_7_days only when the text states a time of 7 days or less. slower only when the text says settlement took longer than 7 days, weeks or months.
- is_complaint is true when the item mainly expresses frustration with the app or with people. A how-to or product description is not a complaint.
- off_app_talk is true when the item reports what people say to each other outside the app, including a sample message the text tells someone to send.
- settle_channel: in_app means paid or marked through a split-app flow, including Splitwise Settle up or Record a payment. direct_upi means a UPI payment made outside any split flow, including a UPI id or UPI link sent in chat. cash means cash. If the text only describes recording or calculating shares, and does not say how money moved, use unclear.
- after_settle_action is marked_received, told_the_group or nothing only when the text says what happened after paying.
- pays_first_role and settles_last_role are self or someone_else only when the text says who paid first or who settled last; otherwise none.
- role is payer, owes, both or observer only when the text shows that role. A how-to that never takes a side is unclear.
- member_not_on_app means someone in the group is not on the split app and so cannot see or pay the split. request_not_noticed means the person did not see the request or notification.
- paid_outside_not_recorded means money was paid another way and the split was not marked as received.
- journey_stage is why_add when the text is about starting or recording a shared expense; between_add_and_settle when the balance is open; settling when people are paying or asking to pay; after_settling only after payment is described as done.
- evidence is one paraphrase of up to 20 words, not a quote.
- low_confidence is true for sarcasm, mixed groups, or text that is too short to tag.
- Text may be English, Hindi or Hinglish. Tag it as written.
Return one JSON object with a results array, one result per item, with the same id."""

HERE = os.path.dirname(os.path.abspath(__file__))
schema = json.load(open(os.path.join(HERE, "schema.json"), encoding="utf-8"))


def api_key():
    key = os.getenv("GROQ_API_KEY", "").strip()
    if key:
        return key
    try:
        import streamlit as st
        secret = st.secrets.get("GROQ_API_KEY", "")
        if secret:
            return str(secret).strip()
    except Exception:
        pass
    return ""


class GroqError(RuntimeError):
    pass


def check_model(key=None, model=None):
    key = key or api_key()
    if not key:
        raise GroqError(
            "GROQ_API_KEY is not configured. Add it to Streamlit secrets or the environment and restart the app."
        )
    model = model or MODEL
    if "whisper" in model.lower():
        raise GroqError(f"{model} is not a text tagging model. Configure an available Groq text model.")
    try:
        resp = requests.get(
            MODELS_URL,
            headers={"Authorization": f"Bearer {key}"},
            timeout=(10, 30),
        )
    except requests.Timeout as e:
        raise GroqError("Groq model check timed out. Check the connection and try again.") from e
    except requests.RequestException as e:
        raise GroqError("Could not reach Groq to check the model. Check the connection and try again.") from e
    if resp.status_code in (401, 403):
        raise GroqError("Groq rejected GROQ_API_KEY. Check the key in Streamlit secrets or the environment.")
    if resp.status_code != 200:
        raise GroqError(f"Could not check Groq model availability (HTTP {resp.status_code}). Try again later.")
    try:
        models = resp.json().get("data", [])
    except (ValueError, AttributeError) as e:
        raise GroqError("Groq returned an unreadable model list. Try again later.") from e
    info = next((m for m in models if isinstance(m, dict) and m.get("id") == model), None)
    if not info:
        raise GroqError(f"Groq model {model} is not available for this API key.")
    if info.get("active") is False:
        raise GroqError(f"Groq model {model} is not active for this API key.")
    inputs = info.get("input_modalities") or []
    outputs = info.get("output_modalities") or []
    if "text" not in inputs or "text" not in outputs:
        raise GroqError(f"Groq model {model} is not an available text model.")
    return info


def _response_error(status, action):
    if status in (401, 403):
        return GroqError("Groq rejected GROQ_API_KEY. Check the key in Streamlit secrets or the environment.")
    if status == 429:
        return GroqError(f"Groq rate limit reached while {action}. Wait and retry, or use the local classifier.")
    if status in (400, 404):
        return GroqError(
            f"Groq could not use model {MODEL} for {action} (HTTP {status}). Check that the model is available."
        )
    if status >= 500:
        return GroqError(f"Groq is temporarily unavailable while {action} (HTTP {status}). Try again later.")
    return GroqError(f"Groq request failed while {action} (HTTP {status}). Try again or use the local classifier.")


def tag_preview(text, source, rid):
    key = api_key()
    if not key:
        raise GroqError(
            "GROQ_API_KEY is not configured. Add it to Streamlit secrets or the environment and restart the app."
        )
    check_model(key=key)
    batch = [{"id": rid, "source_type": source, "text": text}]
    prompt = "Tag these items. " + CODEBOOK + "\n\nItems:\n" + json.dumps(batch, ensure_ascii=False)
    try:
        resp = requests.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={
                "model": MODEL,
                "temperature": 0.1,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": prompt},
                ],
            },
            timeout=(15, 90),
        )
    except requests.Timeout as e:
        raise GroqError("Groq timed out while tagging. Try again or use the local classifier.") from e
    except requests.RequestException as e:
        raise GroqError("Could not reach Groq. Check the connection and try again.") from e
    if resp.status_code != 200:
        raise _response_error(resp.status_code, "tagging")
    try:
        content = resp.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as e:
        raise GroqError("Groq returned an unreadable response. Retry or use the local classifier.") from e
    if not isinstance(content, str):
        raise GroqError("Groq returned an unreadable response. Retry or use the local classifier.")
    start, end = content.find("{"), content.rfind("}")
    if start < 0 or end < 0:
        raise GroqError("Groq reply did not contain valid JSON. Retry or use the local classifier.")
    try:
        out = json.loads(content[start : end + 1])
        validate(out, schema)
    except (ValueError, ValidationError) as e:
        raise GroqError("Groq returned tags that do not match the existing schema. Retry or use the local classifier.") from e
    results = out.get("results") if isinstance(out, dict) else None
    if not isinstance(results, list) or len(results) != 1 or results[0].get("id") != rid:
        raise GroqError("Groq returned tags that do not match the existing schema. Retry or use the local classifier.")
    return results[0]


def groq_json(messages):
    key = api_key()
    if not key:
        raise RuntimeError("GROQ_API_KEY is missing. Get a free key at https://console.groq.com/keys")
    resp = requests.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={
            "model": MODEL,
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
            "messages": messages,
        },
        timeout=(15, 90),
    )
    print(f"groq status {resp.status_code}")
    if resp.status_code == 429:
        wait = int(float(resp.headers.get("retry-after") or 20))
        print(f"groq rate limited, waiting {max(wait, 20)}s")
        time.sleep(max(wait, 20))
        resp = requests.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={
                "model": MODEL,
                "temperature": 0.1,
                "response_format": {"type": "json_object"},
                "messages": messages,
            },
            timeout=(15, 90),
        )
        print(f"groq retry status {resp.status_code}")
    resp.raise_for_status()
    text = resp.json()["choices"][0]["message"]["content"]
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < 0:
        raise ValueError("Groq reply was not JSON")
    return json.loads(text[start : end + 1])


def tag_batch(batch):
    payload = [{"id": b["id"], "source_type": b["source_type"], "text": b["text"]} for b in batch]
    user = (
        "Tag these items. "
        + CODEBOOK
        + "\n\nItems:\n"
        + json.dumps(payload, ensure_ascii=False)
    )
    for attempt in range(4):
        try:
            out = groq_json(
                [
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": user},
                ]
            )
            validate(out, schema)
            ids = {r["id"] for r in out["results"]}
            if ids == {b["id"] for b in batch}:
                return out["results"]
        except (ValidationError, ValueError, KeyError, requests.RequestException) as e:
            print(f"tag retry {attempt + 1}/4: {type(e).__name__}: {e}")
            time.sleep(8)
    print("tag batch failed, sending to hand review:", [b["id"] for b in batch])
    return [{"id": b["id"], "needs_hand_review": True} for b in batch]


def main(src, dst):
    if not api_key():
        print("GROQ_API_KEY is missing. Get a free key at https://console.groq.com/keys")
        print("Or use the no-key path: python chat_batches.py items_raw.jsonl")
        sys.exit(1)
    items = [json.loads(line) for line in open(src, encoding="utf-8") if line.strip()]
    done = {}
    if os.path.exists(dst):
        for line in open(dst, encoding="utf-8"):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("prompt_version") == PROMPT_VERSION and not row.get("needs_hand_review"):
                done[row["id"]] = row
    todo = [it for it in items if it["id"] not in done]
    print(f"resume: keeping {len(done)} tagged items, {len(todo)} left")
    with open(dst, "w", encoding="utf-8") as f:
        for it in items:
            if it["id"] in done:
                f.write(json.dumps(done[it["id"]], ensure_ascii=False) + "\n")
        f.flush()
        tagged_n = len(done)
        for i in range(0, len(todo), BATCH):
            batch = todo[i : i + BATCH]
            for r in tag_batch(batch):
                r["prompt_version"] = PROMPT_VERSION
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            tagged_n += len(batch)
            print(f"tagged {tagged_n}/{len(items)}")
            if i + BATCH < len(todo):
                time.sleep(22)


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "items_raw.jsonl"
    dst = sys.argv[2] if len(sys.argv) > 2 else "tagged.jsonl"
    main(src, dst)
