# Discovery engine: run order

One-time setup (5 minutes)
1. Install Python 3.10 or newer.
2. `pip install jsonschema google-play-scraper requests beautifulsoup4 pandas`
3. Get a free Groq key and set it as `GROQ_API_KEY` from https://console.groq.com/keys
4. Collection uses Splitwise Play Store reviews only.

No Groq API key? Use the no-key path
- Collect: `python collect.py playstore` needs no key.
- Tag: `python chat_batches.py items_raw.jsonl`, paste each file in chat_batches/ into a new Claude chat, append each reply to replies.txt, then `python merge_tags.py replies.txt items_raw.jsonl tagged.jsonl`. Everything after that is unchanged. Note this in the Evidence Log: tagging was done in the Claude app, prompt v7-splitwise.
- If `GROQ_API_KEY` is set, `python tag_items.py items_raw.jsonl tagged.jsonl` tags with Groq, prompt v7-splitwise.

Run
1. `python collect.py playstore` writes items_raw.jsonl (public text only, authors never stored, links and numbers scrubbed) and copies it to items.jsonl until the relevance filter runs. Collection reads Splitwise Play Store reviews only.
2. `python golden.py sample` samples 20 items from items_raw.jsonl and writes golden_labeller.html. Open it, label all 20 items by hand, including about_shared_expense, click Download. Save the file as golden_labels.json in this folder.
3. `python tag_items.py items_raw.jsonl tagged.jsonl` tags with Groq, prompt v7-splitwise. Needs `GROQ_API_KEY`.
4. `python filter_relevant.py` keeps only items tagged about_shared_expense and writes items.jsonl.
5. `python golden.py compare` writes golden_report.html. Relevance is compared first, then the other fields.
6. `python analyze.py` writes findings.html (the 9 brief questions, counts and shares, complaint split, group-type cuts, opportunity ranking). Keep `brief_question_tracker.md` updated after each tagging or analysis run.
7. `python evidence_numbers.py` prints raw collected, AI-kept, tagged, complaint share, golden agreement including relevance, and survey n if responses.csv exists.
8. Survey work is paused. If a later responses.csv exists: `python survey_analysis.py responses.csv` writes survey_report.html, then `python compare_public_survey.py` writes compare_public_survey.html. If responses.csv is missing, the compare script skips and does not invent survey data.

Do step 2 before step 5 and before looking at tagged.jsonl, so the golden set stays a blind check.
If the golden agreement is low on a field, edit the rule for that field in the SYSTEM prompt in tag_items.py, change PROMPT_VERSION, re-run steps 3 to 6, and note both runs in the Evidence Log.

Limits to state in the deck
- Only public, permitted sources. No logged-in pages, no app access, no author names stored.
- Public posts over-represent complaints. The report shows every theme for all kept items and for non-complaints only.
- Settlements that went smoothly leave no public trace. The survey fills that gap.
- Survey CSVs stay off GitHub.
