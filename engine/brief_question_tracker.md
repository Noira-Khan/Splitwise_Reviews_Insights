# Brief question tracker

Product: Splitwise.
Updated: Fri 1 Jan 2027.
Evidence now: 400 of 400 Splitwise Play Store reviews tagged with prompt v7-splitwise. 305 of those 400 are kept as about a shared expense. 95 are kept out as not about a shared expense. 0 reviews are untagged.
Survey: 43 responses, 39 eligible, 16 fully settled today, 23 not fully settled, 11 recorded in Splitwise. No survey count is the 7-day settlement rate.
Golden labels: 20 items in `golden_labels.json`. Compare run on 1 Jan 2027 against the full tagged set. All 20 golden ids were present in `tagged.jsonl`.

Golden agreement from a fresh `python golden.py compare` after tagging reached 400:
- Relevance (`about_shared_expense`): 14/20 = 70%
- Overall: 88/116 = 76%
- `group_type`: 11/16 = 69%
- `journey_stage`: 6/16 = 38%
- `settle_channel`: 15/16 = 94%
- `role`: 16/16 = 100%
- `barriers`: 13/16 = 81%
- `is_complaint`: 13/16 = 81%

All 20 current hand labels have `is_complaint` true. The earlier compare against the previous download of `golden_labels.json` had overall 77/116 = 66% and `is_complaint` 2/16 = 12%. Those old numbers are stale.

The kit README has no numeric pass mark. It says that if agreement is low on a field, edit that field's rule in the SYSTEM prompt, change `PROMPT_VERSION`, and re-run tagging through analysis. Three draft corrections are in `draft_corrections.md`. Those drafts are still unconfirmed. `tagged.jsonl` was not changed. `PROMPT_VERSION` was not bumped.

Status values: Answered, Partial, Not answered.
Refresh this file after tagging finishes, after golden compare, and after any later survey work.

| # | Brief question | Status | What the current evidence can say |
|---|---|---|---|
| 1 | Why do people add shared expenses to an app, and what do they expect to happen next? | Partial | 17 of 305 kept reviews are tagged `keep_count`. `why_added` is unclear on 288. `expected_next` is unclear on 303. One kept review is tagged `settle_soon`. One is tagged `wait_for_trip_or_month_end`. |
| 2 | What happens between an expense being added and it being settled? | Partial | 41 of 305 kept reviews are tagged `between_add_and_settle`, 17 `settling`, and 1 `after_settling`. 188 are tagged `why_add`. 58 are tagged `none`. Most of those rows are still about app friction, ads, daily caps, or settle-up UI. Golden agreement on `journey_stage` is 6/16. |
| 3 | What makes some expenses settle within days and others stay open for months? | Partial | `speed_signal` is `slower` on 3 of 305 kept reviews and unknown on 302. None are tagged `within_7_days`. Two of the three slower rows talk about Splitwise Pay taking days to withdraw. The third is a daily-cap review tagged `slower`. |
| 4 | How do people settle in practice (inside the app, directly through UPI, in cash), and what do they do afterwards? | Partial | `settle_channel` is known on 8 of 305 kept reviews: 4 `in_app`, 3 `direct_upi`, 1 `not_settled`. None are tagged `cash`. `after_settle_action` is unclear on all 305. Golden agreement on `settle_channel` is 15/16. |
| 5 | Who in a group tends to pay first, who tends to settle last, and how do people describe their own role? | Not answered | `role` is `payer` on 4 of 305 kept reviews and unclear on 301. `pays_first_role` and `settles_last_role` are not `self` or `someone_else` on any kept review. Golden agreement on `role` is 16/16, and the 16 hand-kept golden items are all `unclear`. |
| 6 | What do people check, trust or doubt about the balances they see? | Partial | `trust_signal` is known on 7 of 305 kept reviews: 6 `doubts_balance`, 1 `checks_balance`. 5 kept reviews are tagged `doubt_balance_accuracy`. |
| 7 | What do people say to each other, outside the app, about money owed? | Not answered | `off_app_talk` is false on all 305 kept reviews. |
| 8 | How do these patterns differ across group types, group size and amounts involved? | Partial | Kept group types: trip 49, flatmates 20, friends_other 16, couple 9, family 3, unclear 208. Colleagues: 0. Group size is known on 19 kept reviews. Amount band is known on 2. Golden agreement on `group_type` is 11/16. |
| 9 | What unmet needs emerge consistently across conversations? | Partial | 237 of 305 kept reviews are tagged `tool_friction`. 45 kept reviews state an unmet need. The repeated need in this full corpus is adding expenses without a daily cap, wait, ad, or paywall. |
| — | Public posts over-represent complaints, and quiet settlements leave no trace. | Partial | 256 of 305 kept reviews are tagged complaints. Quiet settlements are not visible in these reviews. Survey aggregates: 43 responses, 39 eligible. No survey count is the 7-day settlement rate. Golden agreement on `is_complaint` is 13/16. |

## Insights from the 400 tags

These insights use only the 400 tagged Splitwise reviews. They do not answer the 7-day settlement question. Golden agreement is 70% on relevance and 76% overall. The 3 draft corrections are still pending user review.

1. This corpus is still mostly about recording expenses, not about how fast balances close. Speed is unknown on 302 of 305 kept reviews. Settle channel is unclear on 297.
2. 256 of 305 kept reviews are tagged complaints. Public Play reviews over-represent people with something to complain about. The golden compare agreed with the current hand labels on `is_complaint` for 13 of 16 kept golden items. The 3 misses are hand true and engine false, including one "Fantastic app. Love it!" review.
3. The repeated complaint is free-tier friction while adding expenses: daily caps, wait times, ads, and paywalls. 237 of 305 kept reviews are tagged `tool_friction`. Among non-complaints, `tool_friction` is on 7 of 49.
4. 188 of 305 kept reviews are tagged `why_add`. People are trying to put spends into Splitwise. Daily limits then block that first step. Golden agreement on `journey_stage` is 6/16.
5. Settlement is still thin. 17 kept reviews are tagged `settling`. Several of those are about Splitwise Pay delays, settle-up direction, missing UPI settle options, or a UI that forces settle before adding another expense. One couple review is tagged `after_settling`. The review text says: "My wife and I used to use this app regularly to make sure that our expenses were balanced" and later "We just went back again to make sure that we were still balanced".
6. Trust shows up on 7 kept reviews: wrong amount owed, settling up that is not transparent, simplify-debt leftovers, split owe/owed amounts, a locked Splitwise Pay transfer, a request to see how the number was created, and a roommate tracker that lets people see who paid what.
7. Group type is named on 97 of 305 kept reviews. Trip is the most common named type, 49. Flatmates 20, friends_other 16, couple 9, family 3. 208 are unclear. Colleagues are not named on any kept review.
8. 95 of 400 tagged reviews were kept out as not about a shared expense. Golden relevance agreement is 14/20. Two golden items the hand labels kept were dropped by the engine. Four golden items the hand labels dropped were kept by the engine.
9. Quiet settlements leave no public trace. This corpus cannot show people who settled without writing a review.
10. Do not mark any brief question Answered from these 400 tags. The public reviews still do not show 7-day settlement rates. Survey aggregates are available; no survey count is the 7-day settlement rate. The 3 draft corrections still need user review.

## Counts behind this tracker

- Collected: 400 Splitwise Play Store reviews
- Tagged: 400
- Untagged: 0
- Kept as shared-expense: 305
- Not kept: 95
- Kept complaints: 256
- Kept non-complaints: 49
- Speed known: 3
- Settle channel known: 8
- After-settle action known: 0
- Role known: 4
- Trust signal known: 7
- Off-app talk: 0
- Group size known: 19
- Amount band known: 2
- Kept reviews tagged trip: 49
- Kept reviews tagged flatmates: 20
- Kept reviews tagged `why_add`: 188
- Kept reviews tagged `between_add_and_settle`: 41
- Kept reviews tagged `settling`: 17
- Kept reviews tagged `after_settling`: 1
- Kept reviews tagged `tool_friction`: 237
- Kept reviews tagged `keep_count`: 17
- Expected next known: 2
- Unmet need stated: 45
- Low-confidence tags: 2, both kept out as not about a shared expense
- Golden relevance: 14/20
- Golden overall: 88/116
- Golden `is_complaint`: 13/16
- Golden `journey_stage`: 6/16

## Insights code

Run this from the `engine` folder. It reprints the tracker counts from `tagged.jsonl` and `items_raw.jsonl`. It does not invent labels or survey numbers.

```python
import json
from collections import Counter

raw = {json.loads(line)["id"]: json.loads(line) for line in open("items_raw.jsonl", encoding="utf-8") if line.strip()}
tags = [json.loads(line) for line in open("tagged.jsonl", encoding="utf-8") if line.strip()]
kept = [row for row in tags if row.get("about_shared_expense") is True]

print("collected", len(raw))
print("tagged", len(tags))
print("kept", len(kept))
print("kept_complaints", sum(1 for row in kept if row.get("is_complaint") is True))
print("speed_known", sum(1 for row in kept if row.get("speed_signal") not in (None, "unknown")))
print("settle_known", sum(1 for row in kept if row.get("settle_channel") not in (None, "unclear")))
print("role_known", sum(1 for row in kept if row.get("role") not in (None, "unclear")))
print("trust_known", sum(1 for row in kept if row.get("trust_signal") not in (None, "none", "unclear")))
print("off_app", sum(1 for row in kept if row.get("off_app_talk") is True))
print("group_type", dict(Counter(row.get("group_type") for row in kept)))
print("journey_stage", dict(Counter(row.get("journey_stage") for row in kept)))
print("barriers", dict(Counter(b for row in kept for b in (row.get("barriers") or []))))
print("expected_next", dict(Counter(row.get("expected_next") for row in kept)))
print("why_added", dict(Counter(row.get("why_added") for row in kept)))

for row in tags:
    item = raw.get(row["id"], {})
    print("---")
    print(row["id"], "about=", row.get("about_shared_expense"), "complaint=", row.get("is_complaint"))
    print("stage=", row.get("journey_stage"), "group=", row.get("group_type"), "speed=", row.get("speed_signal"))
    print("settle=", row.get("settle_channel"), "barriers=", row.get("barriers"))
    print("evidence=", row.get("evidence"))
    print((item.get("text") or "")[:280])
```

Windows PowerShell:

```powershell
cd engine
python -c "exec(open('brief_question_tracker.md', encoding='utf-8').read().split('```python')[1].split('```')[0])"
```

Or save the block as a one-off command by pasting it into `python`.

## Next refresh

Tagging of the 400 reviews is complete. After you review the 3 draft corrections, decide whether any prompt rule needs a change. Do not mark a question Answered from these public reviews alone. Survey aggregates are on the discovery page; survey rows stay off GitHub.
