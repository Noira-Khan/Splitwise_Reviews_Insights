# Discovery-engine slides (local markdown draft)

Status: local draft of discovery-engine slides only. Not a full 10-slide deck. No MVP slides. Not exported. Not hosted.
Updated: Fri 1 Jan 2027.
No fellow name on these slides.
Every count below comes from the 1 Jan 2027 pipeline run. Survey aggregates: 43 responses, 39 eligible. No survey count is the 7-day settlement rate.

---

## Slide: The discovery engine tags 400 public Splitwise reviews, then checks 20 by hand

How it works:

1. Collect public Splitwise Play Store reviews. Scrub links, emails, UPI-like handles and phone numbers. Do not store author names.
2. Hand-label 20 items, including whether each item is about a shared expense, before looking at AI tags.
3. Tag each raw item against a fixed codebook, prompt `v7-splitwise`.
4. Keep only items tagged about a shared expense.
5. Compare the engine with the 20 hand labels, starting with relevance.
6. Count themes against the 9 brief questions, split complaints from non-complaints, and rank opportunity areas.

This run: 400 collected, 400 tagged, 305 kept, 95 kept out.

Limits to keep on the slide: public sources only. Public posts over-represent complaints. Quiet settlements leave no public trace. Survey rows stay off GitHub.

---

## Slide: 305 of 400 tagged reviews are about a shared expense; 256 of those 305 are complaints

| Count | Number |
|---|---|
| Raw Splitwise Play Store reviews | 400 |
| Tagged with `v7-splitwise` | 400 |
| Kept as about a shared expense | 305 |
| Kept out | 95 |
| Complaints among kept items | 256 (84%) |
| Non-complaints among kept items | 49 |
| Low-confidence tags | 2, both kept out |

Source: `python evidence_numbers.py`, `tagged.jsonl`, `findings.html`.

---

## Slide: Public reviews talk about adding expenses; they almost never say how fast a balance closed

From 305 kept items in `findings.html` and `brief_question_tracker.md`:

- Why added: `keep_count` 17. Unclear 288.
- Expected next: unclear 303. `settle_soon` 1. `wait_for_trip_or_month_end` 1.
- Journey stage: `why_add` 188. `none` 58. `between_add_and_settle` 41. `settling` 17. `after_settling` 1.
- Speed: unknown 302. `slower` 3. `within_7_days` 0.
- Settle channel: unclear 297. `in_app` 4. `direct_upi` 3. `not_settled` 1. `cash` 0.
- After settling: unclear 305.
- Role: unclear 301. `payer` 4.
- Off-app talk: 0.
- Trust: none 298. `doubts_balance` 6. `checks_balance` 1.

Engine evidence paraphrases already in `findings.html`, with item ids:

- takes 5 days to get your money and difficult to withdraw (`5a7878506ac8`)
- payment process takes many days and has weekly withdrawal limit (`560860c9d56c`)
- no option to settle via Google Pay / Phone Pe (`d7eba7aea66d`)

These public reviews do not answer the 7-day settlement rate. No brief question is marked Answered.

---

## Slide: The repeated kept-item barrier is tool friction, and it shrinks on non-complaints

From `findings.html`, kept items:

| Barrier | All kept | Non-complaints | Complaints |
|---|---|---|---|
| `tool_friction` | 237 (78%) | 7 (14%) | 230 (90%) |
| `other` | 19 (6%) | 1 (2%) | 18 (7%) |
| `doubt_balance_accuracy` | 5 (2%) | 1 (2%) | 4 (2%) |
| `member_not_on_app` | 4 (1%) | 1 (2%) | 3 (1%) |
| `paid_outside_not_recorded` | 2 (1%) | 1 (2%) | 1 (0%) |

Opportunity ranking in `findings.html` uses share of non-complaint kept items times an assumed product-influence weight. Rank 1 is `tool_friction`, score 0.043. Ranks 2 to 4 are `paid_outside_not_recorded`, `member_not_on_app`, and `doubt_balance_accuracy`, each score 0.020.

45 kept items state an unmet need. 5 of those unmet-need strings are `unclear`. Repeated exact strings that appear twice include daily-limit and subscription wording, such as "daily limit on free users" and "subscription required for basic features".

Group type on kept items: unclear 208, trip 49, flatmates 20, friends_other 16, couple 9, family 3, colleagues 0.

---

## Slide: Golden agreement is 14/20 on relevance and 88/116 overall; 3 draft corrections still need review

Golden set: 20 hand-labelled Splitwise reviews. Compare run on 1 Jan 2027 after 400 tags. Hand labels were not changed.

| Field | Agreement |
|---|---|
| Relevance | 14/20 = 70% |
| `group_type` | 11/16 = 69% |
| `journey_stage` | 6/16 = 38% |
| `settle_channel` | 15/16 = 94% |
| `role` | 16/16 = 100% |
| `barriers` | 13/16 = 81% |
| `is_complaint` | 13/16 = 81% |
| Overall | 88/116 = 76% |

Where relevance failed:

- Hand kept, engine dropped: `9a35d4fa700b`, `8391cb5e3ea2`
- Hand dropped, engine kept: `592822230288`, `0c99bcc03c38`, `04be18d9019b`, `d34020c87cce`

Three draft corrections are in `engine/draft_corrections.md`. They are unconfirmed. They have not been applied to `tagged.jsonl`. `PROMPT_VERSION` was not changed.

The kit has no numeric pass mark. Lowest field on this run: `journey_stage` 6/16.

---

## Slide: These public findings cannot see quiet settlements; survey aggregates fill part of that gap

- 256 of 305 kept reviews are complaints. Non-complaint cuts are in `findings.html`.
- Speed is unknown on 302 of 305 kept reviews.
- Off-app talk is 0.
- Survey: 43 responses, 39 eligible, 16 fully settled today, 23 not, 11 recorded in Splitwise. No survey count is the 7-day settlement rate.
- Next user step: review the 3 draft corrections. Hosting and the MVP are later.

Local files: `engine/findings.html`, `engine/golden_report.html`, `engine/evidence_log.md`, `engine/brief_question_tracker.md`.
