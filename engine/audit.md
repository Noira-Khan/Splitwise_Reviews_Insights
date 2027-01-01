# Splitwise discovery · Reviewed evidence log

The baseline reflects the original run. Three corrections are applied in the reviewed export. No benchmark rescoring.

## Sources and volume

| Step | File | Count |
|---|---|---|
| Raw collected | `items_raw.jsonl` | 400 Splitwise Play Store reviews |
| Source type | play_review | 400 |
| Tagged | `tagged.jsonl` | 400 unique rows |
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
- Prompt versions used: {'Splitwise': 400}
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



## Accepted corrections

### 9a35d4fa700b
The ad interrupts expense entry. Include the review and tag tool friction.

about_shared_expense False → True · barriers [] → ['tool_friction']

> I've been using this app for almost 10 years, it's been great. Now they hide their previously free features behind a paywall. You do get a couple expenses to add for free, but have to wait for a 10 second ad before using. This change was t communicated, and the pro/paid version is ridiculously overpriced. I'm sad to say I'll have to look for something else.

### 4745c69746a7
The writer describes routine tracking. No particular stage is stated. Leave complaint status unchanged.

journey_stage between_add_and_settle → none

> My house mates and I use this on a regular basis to keep track of our relative spending. We always know who owes what and when and also have a record of it. Fantastic app. Love it!

### 8391cb5e3ea2
Friends had to text the writer to check Splitwise. Friends and off-app contact are explicit. Timing and payment channel remain unspecified.

about_shared_expense False → True · group_type unclear → friends_other · off_app_talk False → True

> the app works fine and the ui is pleasantly fast, but way too noisy with notifications. i had notifications on for "miscellaneous activity" and got a notification to connect my bank account. that's not even activity of any kind, so now I don't trust your categorization and turn off everything. sorry, I guess my friends have to text me to remind me to look into splitwise now. you've sent me a push notification AND an email.... why....

## Survey and interpretation

39 of 43 respondents shared an expense recently. 20 partial, 3 unsettled, 16 complete. Of 23 open cases, 8 cited awkwardness (1 of 6 open Splitwise cases). External UPI was unmarked for 7 of 31 external UPI respondents. S35 and S36 describe recording issues. S42 reports a missed chance to settle. No reliable seven-day denominator. Reviews overrepresent complaints. Neither source establishes causality.

## Golden set · Reviewer wording as supplied, sometimes clipped

### 04be18d9019b

> This is a category defining app. This should not have been monetized through forcefully halting adding expenses at the count of 10 in the free version. I'm sure they could have grown in other ways. With such a wide userbase, they could have gone into accounting software and made millions of users on day 1. Yet they destroyed everything in one shot with the stupid move. Unfortunate, Regrettable and Sad

- about_shared_expense · human False · model True

### 8391cb5e3ea2

> the app works fine and the ui is pleasantly fast, but way too noisy with notifications. i had notifications on for "miscellaneous activity" and got a notification to connect my bank account. that's not even activity of any kind, so now I don't trust your categorization and turn off everything. sorry, I guess my friends have to text me to remind me to look into splitwise now. you've sent me a push notification AND an email.... why....

- about_shared_expense · human True · model False
- group_type · human friends_other · model unclear
- journey_stage · human between_add_and_settle · model none
- settle_channel · human in_app · model unclear

### ed2a3d411f13

> Wants to be more than it is. A useful app, that helps manage group expenses. But one whose monitisation strategy has got in the way, caused it to add too many useless features and now clamp down on the free tier. Having used this for several years of trips. There's now better, simpler, free alternative. Leaving Splitwise without much of a reason to be.

- group_type · human unclear · model trip
- journey_stage · human why_add · model none

### 9a35d4fa700b

> I've been using this app for almost 10 years, it's been great. Now they hide their previously free features behind a paywall. You do get a couple expenses to add for free, but have to wait for a 10 second ad before using. This change was t communicated, and the pro/paid version is ridiculously overpriced. I'm sad to say I'll have to look for something else.

- about_shared_expense · human True · model False
- barriers · human ['tool_friction'] · model []

### 07c613b658b1

> Please always give the option to choose the Settle up direction, if I owe someone it only gives the option for me to settle up, but sometimes my friends prepay for a future purchase.

- group_type · human friends_other · model unclear
- journey_stage · human why_add · model settling
- barriers · human ['paid_outside_not_recorded', 'tool_friction'] · model ['tool_friction']

### 0c99bcc03c38

> Not great. Some people in my town can do in app transfers but others can't, the main page says what I owe but doesn't do the clever reverse calculations, just a bit messy overall. Not impressed. Settling up is not transparent at all, it creates custom balances between people and I'm just meant to trust this and not ask questions. Weird. Also the main page say "balance" but this is wrong, it means "remaining balance", so again it's hiding the full picture and making it unnecessarily confusing

- about_shared_expense · human False · model True

### e426ff0e0514

> App used to be good, now it's completely unusable. Can't do anything without an ad and it stops you from adding expenses after a while. Crazy stuff

- journey_stage · human none · model why_add

### d34020c87cce

> Extremely hard to split a receipt across multiple people. one person needs to do everything.

- about_shared_expense · human False · model True

### 4a258a81a542

> Splitwise is great for tracking shared expenses, but it would be even better with a **shared fund feature**. One member could create a fund and one be responsible for managing it, while other members contribute money. Expenses could then be recorded and deducted from the fund, with everyone able to see contributions, expenses, and the remaining balance. This would be very useful for trips, events, group projects, and shared household expenses.

- barriers · human ['tool_friction'] · model []
- is_complaint · human True · model False

### d7d2228fa9de

> The app is really helpful in managing group expenses and one-to-one expense records. However with a slight tweaking, the option to review monthy expenses can be added so that user can have a glance and stock of his expenditures. E-mail at end of month are not of much utility. Given 5 ⭐

- is_complaint · human True · model False

### 9b06b6b8bef2

> new redesign is terrible, makes the interface less user friendly. Everything visually blends together so it's hard to quickly see what you want. I can't imagine having to learn how to use the app for this first time with this design. Amazing app if you need to split living or trip expenses with other people. Super easy to use and has everything you could need.

- journey_stage · human none · model why_add

### 4745c69746a7

> My house mates and I use this on a regular basis to keep track of our relative spending. We always know who owes what and when and also have a record of it. Fantastic app. Love it!

- journey_stage · human none · model between_add_and_settle
- is_complaint · human True · model False

### c69471381099

> I have been using Splitwise for years now. The recent update that adds 10 sec ads after adding each expense and only able to add 4 expense per day is ridiculous. I am not willing to pay for a subscription model, one time charge would have been fine. However restricting the basic features which have been available for years is even more ridiculous. I may need to start looking for an alternative app and ask my friends to switch over as well.

- group_type · human friends_other · model unclear

### 49573bc20046

> So disappointed with the recent update, what the heck happened.. It was working great and suddenly you decide to add in a limit of only 3 expenses per day, and you have to wait through an ad before each one!?? This makes Splitwise unusable for most people. Like others here, I'll be looking around for something else if it doesn't change soon. It was working so well, I don't get why this was necessary. For others - you can go to apkmirror, download version 23.8.1 and you can go back to no ads.

- journey_stage · human none · model why_add

### bee5cf8b6b9d

> Once great app, ruined by greed. The free tier was fine for my needs. I didn't need the features in the pro tier. Then suddenly it was changed so the free tier only allows 3 expenses per day, rendering it useless for most people. There are plenty of other bill splitting apps out there that offer the basic things for free so don't waste your time with this app.

No recorded disagreement.

### 518d9b1d25ac

> The Entry works good, but when you get invited to join a team, you have to buy a pro license if you want to do more than 4 Entries. If someone turns on the simplify mode, you get just a number you owe or someone owes you, there is no way to reconstruction of how this number was created, you just need to trust the number, what for me is a no-go, so I cancelled my subscription after using it once, personally I can't recommend it to people who like to understand how the number they owe was created.

No recorded disagreement.

### 7ceb2058cb47

> Awful with very limited functionality with nag screens, then blocking you from using it until you pay for subscription. Each expense you add there is a mandatory 10 second nag screen you can't dismiss (otherwise it resets the timer). Then after 3 expenses (not whole trips) it will not allow you to add any more in 24hrs until you pay for a subscription. I get you're trying to get people to subscribe but this aggressiveness kills the basic premise/UX of the app and is a complete turn-off.

- journey_stage · human none · model why_add

### 5a0446e739d9

> Used to be good but after the last update they're basically forcing us to buy their pro version. Showing unnecessary ads, limiting users to add upto 3 transactions per day. So you mean if I'm out with my friends, I can't split the share without a pro membership as obviously there are gonna be more than 3 transactions. They're just getting greedy and I think it's time to look for alternatives.

- group_type · human unclear · model friends_other
- journey_stage · human none · model between_add_and_settle

### 4426c6f7efe4

> It would be great if I can split the bill with just the name of people only without requiring their email or phone number. So it will surf as my personal reminder. And after I convince them IRL to install the app I can associate the name with the account later. I find it hard to push the app on other people. In large groups there is always at least 1 person who not willing to use the app rendered it unusable to others.

- journey_stage · human none · model between_add_and_settle

### 592822230288

> Here's another app that requires more personal info which I'm not a fan of. It takes time to add multiple expenses and you are limited to 10 transactions per day before monthly subscription. Albeit, it's transparent. Timing of delivery is more old school than other bank apps that are more direct and funds generally available within 24 hours. I used this app for a trip but really see it more useful for one off splits.

- about_shared_expense · human False · model True
## How to read the discovery findings

The study uses 400 public Play Store records and 43 survey responses. After the three accepted edits, 307 reviews were relevant. We kept 39 survey respondents who had shared an expense within the previous three months. Eleven reported recording it in Splitwise. We used Q5 to identify those users even when the written account mentioned a second app. Survey codes such as S42 refer to spreadsheet rows. These two sources have different units and should never be pooled into a single percentage.

### How we counted the survey

- Q6 gives current status. The 23 open expenses include 20 partly settled and three reported as unsettled. We do not know how many shares remained or how old those expenses were.
- Q7 describes timing. Eight respondents with open expenses also chose a time range. For the completed-case comparison we used only the 16 fully settled responses. Ten selected same day, four within seven days, one one-to-four weeks and one over a month. We used the answer categories as given, including the overlapping one-week boundary.
- We counted Q8, Q10b and Q11 as multiple-choice questions, using the number of people as the base in Findings. Survey charts labelled selections instead show the distribution across recorded answer choices. One person selected cash and unmarked UPI. One marked both checking amounts and checking nothing.
- Q9 reasons use the 23 open cases, including five blanks. For example, S8 selected awkwardness but reported completing settlement, so we excluded that answer from the breakdown of open cases.
- S35 and S36 described trouble entering costs. S42 mentioned an unspecified limit. Treating all three as confirmed daily entry caps would overstate the evidence. S37 described a transfer limit. S41’s checkbox and written response differed on recording, so we kept the story separate from the UPI count.
- Q10a trust scores of 4 or 5 count as high. Missing amounts and people’s confidence that every bill has been entered were not measured directly.
- Q11 describes communication choices, not transcripts. We retained tick-box counts even when the written response differed, including S2, S6 and S20. Silence in a survey response tells us little about who actually paid.
- “Quick” in the comparison table combines fully settled status with a same-day or within-seven-days selection. This cannot measure the product metric without entry times and final payment records.

### How we checked the review tags

- 258 of 307 reviewed items were tagged as complaints. App friction appeared in 231 of these and 7 of the 49 remaining reviews. These labels are provisional. The hand-labelled sample called all 20 items complaints, including positive wording. We cannot estimate complaint prevalence across all customers.
- We checked the summaries behind the three slower tags. The five-day withdrawal, unspecified delay and entry limit do not establish full settlement beyond seven days. The two expectation tags are also unsupported by their saved summaries. We retained the original tags for inspection and excluded them from behavioural conclusions.
- We removed five “unclear” values from 45 nonempty unmet-need fields. We counted 15 entry-limit references among 40 remaining summaries with a text match on unlimited entries, limits on adding expenses, daily limits, per-day entries or transaction limits. The exact rule and matching items are in Findings, question 9, and questions.js.
- Keeping non-complaint reviews and comparing 14 quick survey cases with the 23 open cases gives quieter experiences a place in the study. It cannot fully correct for who chooses to post or respond.
