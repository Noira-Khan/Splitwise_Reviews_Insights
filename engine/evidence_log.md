# AI Evidence Log

Status: public log for mentors. Survey rows and golden labels stay off GitHub.
Updated: Fri 1 Jan 2027.
Product: Splitwise.
Survey: 43 responses, 39 eligible (Q1 yes). Public aggregates only. No survey count is the 7-day settlement rate. Survey files stay off GitHub.

This draft uses only pipeline files in this folder. It does not invent labels, survey answers, quotes, or counts.

## 1. Sources and volume

| Step | File | Count |
|---|---|---|
| Raw collected | `items_raw.jsonl` | 400 Splitwise Play Store reviews |
| Source type | play_review | 400 |
| Tagged | `tagged.jsonl` | 400 unique rows, prompt `v7-splitwise` |
| Schema failures sent to hand review | `needs_hand_review` | 0 |
| Kept as about a shared expense | `about_shared_expense` true | 305 |
| Kept out as not about a shared expense | | 95 |
| `items.jsonl` after `filter_relevant.py` | | 305 |
| Findings | `findings.html` | written from the 305 kept items |
| Low-confidence tags | | 2, both kept out as not about a shared expense |

Collection rules used: public Splitwise Play Store reviews only. Links, emails, UPI-like handles and phone numbers were scrubbed. Author names were not stored. No UPI IDs, phone numbers, bank details, payment screenshots, or names of people in a respondent's group were collected.

`python evidence_numbers.py` on 1 Jan 2027 printed:

- Raw items collected: 400 from items_raw.jsonl
- play_review: 400
- AI-kept items (about_shared_expense): 305
- items.jsonl currently holds 305 rows
- Items tagged successfully: 400; sent to hand review after a failed schema check: 0
- Complaint share among AI-kept items: 256/305 = 84%
- Non-complaints among AI-kept items: 49
- Low-confidence tags among successfully tagged items: 2
- Prompt versions used: {'v7-splitwise': 400}
- Survey file `engine/Survey responses.xlsx`: 43 responses. Eligible Q1 yes: 39. Q1 no: 4.

## 2. Golden set

Hand labels: 20 Splitwise Play Store reviews in `golden_labels.json`. That file stays off the public GitHub repo.
Golden item ids: `golden_items.json`.
Compare command: `python golden.py compare` on 1 Jan 2027, after tagging reached 400.
Report: `golden_report.html`.
All 20 golden ids were present in `tagged.jsonl`.
`golden_labels.json` was not changed.

Current hand labels: all 20 items have `is_complaint` true. 16 items have `about_shared_expense` true. 4 have `about_shared_expense` false.

### Agreement after full tagging

| Field | Agreement |
|---|---|
| Relevance (`about_shared_expense`) | 14/20 = 70% |
| `group_type` | 11/16 = 69% |
| `journey_stage` | 6/16 = 38% |
| `settle_channel` | 15/16 = 94% |
| `role` | 16/16 = 100% |
| `barriers` | 13/16 = 81% |
| `is_complaint` | 13/16 = 81% |
| Overall | 88/116 = 76% |

The earlier compare against a previous download of `golden_labels.json` had overall 77/116 = 66% and `is_complaint` 2/16 = 12%. Those old numbers are stale.

The kit README has no numeric pass mark. It says: if golden agreement is low on a field, edit the rule for that field in the SYSTEM prompt in `tag_items.py`, change `PROMPT_VERSION`, re-run tagging through analysis, and note both runs in the Evidence Log.

That prompt change has not been made. The 3 draft corrections below are still pending user review. `tagged.jsonl` was not edited. `PROMPT_VERSION` is still `v7-splitwise`.

## 3. Where the engine failed

Relevance, hand true and engine false (2):

- `9a35d4fa700b`: adding a couple of expenses for free, then a 10 second ad.
- `8391cb5e3ea2`: noisy notifications; friends have to text the writer to look into Splitwise.

Relevance, hand false and engine true (4):

- `592822230288`: adding expenses, 10 transactions per day, used for a trip.
- `0c99bcc03c38`: what I owe, settling up, remaining balance.
- `04be18d9019b`: free version stops adding expenses at 10.
- `d34020c87cce`: hard to split a receipt across multiple people.

`is_complaint` agreed on 13 of 16 hand-kept items. The 3 misses are all hand true and engine false:

- `4a258a81a542`: shared-fund feature request. Engine `is_complaint` false.
- `4745c69746a7`: "Fantastic app. Love it!" Engine `is_complaint` false.
- `d7d2228fa9de`: "really helpful" review that asks for a monthly expense view and gives 5 stars. Engine `is_complaint` false.

`journey_stage` agreed on 6 of 16. The engine often tagged `why_add` or `between_add_and_settle` on free-tier limit and redesign reviews that the hand labels marked `none`.

`group_type` agreed on 11 of 16. Examples from `golden_report.html`: `c69471381099` and `07c613b658b1` hand `friends_other`, engine `unclear`; `5a0446e739d9` hand `unclear`, engine `friends_other`; `ed2a3d411f13` hand `unclear`, engine `trip`.

Full mismatch table: `golden_report.html`.

## 4. Draft corrections pending user review

These 3 drafts are copied from `draft_corrections.md`. They were written when 366 of 400 reviews were tagged. The 1 Jan 2027 compare on the full 400-item tagged set produced the same agreement numbers. The user has not confirmed these drafts. They have not been applied to `tagged.jsonl`. Do not treat them as accepted corrections.

### Draft 1 — `9a35d4fa700b` relevance (unconfirmed)

Item text: "I've been using this app for almost 10 years, it's been great. Now they hide their previously free features behind a paywall. You do get a couple expenses to add for free, but have to wait for a 10 second ad before using. This change was t communicated, and the pro/paid version is ridiculously overpriced. I'm sad to say I'll have to look for something else."

Hand label: `about_shared_expense` true, `barriers` [`tool_friction`], `is_complaint` true.
Engine: `about_shared_expense` false, `barriers` [], `is_complaint` true.

Draft correction, pending review: set `about_shared_expense` to true and include `tool_friction` in `barriers`.

### Draft 2 — `4745c69746a7` journey stage (unconfirmed)

Item text: "My house mates and I use this on a regular basis to keep track of our relative spending. We always know who owes what and when and also have a record of it. Fantastic app. Love it!"

Hand label: `journey_stage` none, `is_complaint` true.
Engine: `journey_stage` between_add_and_settle, `is_complaint` false.

Draft correction, pending review: set `journey_stage` to none.

This item also disagrees on `is_complaint`. The current hand label is true. The engine is false. Check that field against the item text before treating either value as the correction. Do not change `golden_labels.json` from this draft.

### Draft 3 — `8391cb5e3ea2` relevance (unconfirmed)

Item text: "the app works fine and the ui is pleasantly fast, but way too noisy with notifications. i had notifications on for \"miscellaneous activity\" and got a notification to connect my bank account. that's not even activity of any kind, so now I don't trust your categorization and turn off everything. sorry, I guess my friends have to text me to remind me to look into splitwise now. you've sent me a push notification AND an email.... why...."

Hand label: `about_shared_expense` true, `group_type` friends_other, `journey_stage` between_add_and_settle, `settle_channel` in_app, `is_complaint` true.
Engine: `about_shared_expense` false, `is_complaint` true. Because the engine marked relevance false, the other shared-expense fields were left unclear or none.

Draft correction, pending review: set `about_shared_expense` to true, then tag the other fields from the text only. Do not copy the hand labels into `tagged.jsonl` unless each field is confirmed against the review.

## 5. What the kept reviews can and cannot say

From `brief_question_tracker.md` and `findings.html`, on the 305 kept items:

- Speed is unknown on 302. 3 are tagged `slower`. None are tagged `within_7_days`.
- Settle channel is known on 8: 4 `in_app`, 3 `direct_upi`, 1 `not_settled`.
- After-settle action is unclear on all 305.
- Role is `payer` on 4 and unclear on 301.
- Off-app talk is 0.
- Group type is named on 97. Trip 49 is the most common named type.
- `tool_friction` is on 237 of 305 kept items, and on 7 of 49 non-complaints.
- 45 kept items state an unmet need.

Public posts over-represent complaints. Quiet settlements leave no public trace.

## 5b. Survey findings from the local file

Source: `engine/Survey responses.xlsx`, sheet `Form responses 1`. The existing `survey_analysis.py` expects an older Q1–Q9 CSV layout, so these counts were read from the actual columns in the Excel file. No answers were invented.

- Responses: 43
- Eligible (Q1 yes, shared an expense in the last 3 months): 39
- Q1 no: 4. Those 4 rows still contain later answers in the export. Findings below use the 39 eligible rows only.
- Eligible Q2 group type: Friends 12, Trip 10, Flatmates 9, Family 5, Colleagues 2, Couple 1
- Eligible Q4 who paid: I paid part 21, I paid all 13, Someone else paid 5
- Eligible Q6 where it stands today: Partly settled 20, Fully settled 16, Not settled 3
- Eligible Q7: Same day 10, Within 7 days 8, Over a month 4, 1 to 4 weeks 2, blank 15
- Eligible Q7 same day or within 7 days: 18 of 39
- Eligible fully settled and Q7 same day or within 7 days: 14 of 39
- Eligible Q8, tick-all counts: Paid on UPI outside the split and marked as received 24; Paid on UPI outside the split and not marked 7; Cash 3; In App's split flow 1; blank 5
- Eligible Q9: blank 13, Other 11, Awkward to ask 9, Waiting for trip or month end 4, Unsure the balance is right 1, Small amount 1
- Among eligible rows that are not fully settled (23): Awkward to ask 8, Other 6, blank 5, Waiting for trip or month end 3, Unsure the balance is right 1
- Eligible Q11, tick-all counts: Said in person 17, Messaged 14, Nothing 11, Joked 6, blank 3
- Eligible Q12 free text answered: 12 of 39
- Eligible Q13 free text present: 39 of 39

Mapped tags used on the Discovery engine page, from the survey wording only:
- Q2 Friends → `friends_other`; Trip/Flatmates/Couple/Colleagues/Family kept as those group types
- Q4 I paid all → `payer`; I paid part → `both`; Someone else paid → `owes`
- Q7 Same day or Within 7 days → `within_7_days`; 1 to 4 weeks or Over a month → `slower`
- Q8 In App's split flow → `in_app`; UPI outside the split → `direct_upi`; Cash → `cash`
- Q9 Awkward to ask → `social_awkwardness`; Unsure the balance is right → `doubt_balance_accuracy`; Waiting for trip or month end → `waiting_for_lump_sum`; Small amount → `small_amount`; Other → `other`

Timestamps are not shown on the Discovery engine page. The file has no name, email, phone, UPI ID, or payment-screenshot columns. Free text was scanned for those patterns before display.

No brief question is marked Answered from these public reviews.

## 6. Limits

- Only public, permitted sources. No logged-in pages, no app access, no author names stored.
- Public posts over-represent complaints. `findings.html` shows every theme for all kept items and for non-complaints only.
- Settlements that went smoothly leave no public trace.
- Survey CSVs and the local Excel export stay off GitHub.
- Golden agreement is a 20-item check, not a full re-label of the 400.
- Draft corrections are unconfirmed.

## 7. Still needed from the user

1. Review the 3 draft corrections next to the original item text. Reply OK only after all 3 are true to the items.
2. Hosting and GitHub push of this public log still need to be done when asked.
3. MVP tests are later. This log does not invent MVP test results.
