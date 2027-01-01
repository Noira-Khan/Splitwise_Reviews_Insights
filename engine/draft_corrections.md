# Step 6 draft corrections

These drafts come from a fresh `python golden.py compare` on 31 Dec 2026
Golden labels: `engine/golden_labels.json` (20 Splitwise items, not changed by this run).
Engine tags: `engine/tagged.jsonl`, prompt v7-splitwise, 366 of 400 reviews tagged.
Compare report: `engine/golden_report.html`.

Current hand labels: all 20 items have `is_complaint` true. 16 items have `about_shared_expense` true. 4 have `about_shared_expense` false.

Agreement from this run:
- Relevance (`about_shared_expense`): 14/20 = 70%
- Overall: 88/116 = 76%
- `is_complaint`: 13/16 = 81%
- `journey_stage`: 6/16 = 38%
- `group_type`: 11/16 = 69%
- `barriers`: 13/16 = 81%
- `settle_channel`: 15/16 = 94%
- `role`: 16/16 = 100%

The earlier compare on this same tagged set, against the previous download of `golden_labels.json`, had overall 77/116 = 66% and `is_complaint` 2/16 = 12%. Those old numbers are stale.

The kit README has no numeric pass mark. It says: if golden agreement is low on a field, edit the rule for that field in the SYSTEM prompt in `tag_items.py`, change `PROMPT_VERSION`, re-run tagging through analysis, and note both runs in the Evidence Log.

Do not change `golden_labels.json`. Open each draft next to the original item text. Fix any wording that does not match what the item actually says. Reply OK only after all 3 are true to the items.

`tagged.jsonl` was not edited. These are drafts only.

Old PhonePe-era draft corrections do not apply to this Splitwise set. Do not use them.

## Draft 1 — `9a35d4fa700b` relevance

Item text: "I've been using this app for almost 10 years, it's been great. Now they hide their previously free features behind a paywall. You do get a couple expenses to add for free, but have to wait for a 10 second ad before using. This change was t communicated, and the pro/paid version is ridiculously overpriced. I'm sad to say I'll have to look for something else."

Hand label: `about_shared_expense` true, `barriers` [`tool_friction`], `is_complaint` true.
Engine: `about_shared_expense` false, `barriers` [], `is_complaint` true.

The v7-splitwise rule says a Splitwise review is about a shared expense when it talks about adding expenses, or a daily limit that blocks adding shared expenses. This review says the user can add only a couple of expenses for free, then must wait through a 10 second ad. The engine dropped a review that the hand label and that rule both keep.

Draft correction: set `about_shared_expense` to true and include `tool_friction` in `barriers`.

## Draft 2 — `4745c69746a7` journey stage

Item text: "My house mates and I use this on a regular basis to keep track of our relative spending. We always know who owes what and when and also have a record of it. Fantastic app. Love it!"

Hand label: `journey_stage` none, `is_complaint` true.
Engine: `journey_stage` between_add_and_settle, `is_complaint` false.

The codebook says `between_add_and_settle` is for text about a balance that is still open. This review says the housemates keep track and always know who owes what. It does not say a balance stayed open, or that anyone was waiting to settle. The engine inferred an open-balance stage the text does not state.

Draft correction: set `journey_stage` to none.

This item also disagrees on `is_complaint`. The current hand label is true. The engine is false. The review says "Fantastic app. Love it!" Check that field against the item text before treating either value as the correction. Do not change `golden_labels.json` from this draft.

## Draft 3 — `8391cb5e3ea2` relevance

Item text: "the app works fine and the ui is pleasantly fast, but way too noisy with notifications. i had notifications on for \"miscellaneous activity\" and got a notification to connect my bank account. that's not even activity of any kind, so now I don't trust your categorization and turn off everything. sorry, I guess my friends have to text me to remind me to look into splitwise now. you've sent me a push notification AND an email.... why...."

Hand label: `about_shared_expense` true, `group_type` friends_other, `journey_stage` between_add_and_settle, `settle_channel` in_app, `is_complaint` true.
Engine: `about_shared_expense` false, `is_complaint` true. Because the engine marked relevance false, the other shared-expense fields were left unclear or none.

The review is mainly about noisy notifications. It also says friends now have to text the writer to look into Splitwise. The hand label kept the item as about a shared expense. The engine dropped it, so the other shared-expense fields on this item do not match.

Draft correction: set `about_shared_expense` to true, then tag the other fields from the text only. Do not copy the hand labels into `tagged.jsonl` unless you confirm each field against the review.

## Other real mismatches, not drafted as the 3 corrections

These are in `golden_report.html`. They are listed so the Evidence Log can show where the engine failed. They are not extra drafts.

Relevance, hand false and engine true:
- `592822230288`: adding expenses, 10 transactions per day, used for a trip.
- `0c99bcc03c38`: what I owe, settling up, remaining balance.
- `04be18d9019b`: free version stops adding expenses at 10.
- `d34020c87cce`: hard to split a receipt across multiple people.

`is_complaint` agreed on 13 of 16 hand-kept items. The 3 misses are all hand true and engine false:
- `4a258a81a542`: shared-fund feature request. Engine `is_complaint` false.
- `4745c69746a7`: "Fantastic app. Love it!" Engine `is_complaint` false.
- `d7d2228fa9de`: "really helpful" review that asks for a monthly expense view and gives 5 stars. Engine `is_complaint` false.

The prompt says `is_complaint` is true when the item mainly expresses frustration with the app or with people. A how-to or product description is not a complaint. Check those 3 rows against the item text. Do not change the hand labels from this file.

`journey_stage` agreed on 6 of 16. Besides draft 2, the engine often tagged `why_add` or `between_add_and_settle` on free-tier limit and redesign reviews that the hand labels marked `none`.

`group_type` agreed on 11 of 16. Examples: `c69471381099` and `07c613b658b1` hand `friends_other`, engine `unclear`; `5a0446e739d9` hand `unclear`, engine `friends_other` after "out with my friends"; `ed2a3d411f13` hand `unclear`, engine `trip` after "several years of trips".
