# Splitwise Growth PM project: what you do, in order

Updated Thu 24 Dec 2026, 10:09 PM IST. Groq API tagging is going on
Product: Splitwise. North Star Metric: share of shared expenses fully settled within 7 days.
Plan: finish discovery, 3 MVP tests, deck and submit by Sat 9 Jan 2027, 8:00 PM IST.
Official deadline: Sun 10 Jan 2027, 3:59 PM IST.

The brief allows a survey 45 Survey work is done. Discovery-engine work comes first. Analysis, tagging, coding and slide-filling are done for you from what you send back.
Where an API key is needed, use a free Groq key from https://console.groq.com/keys. The key name is GROQ_API_KEY.

Hosting path: put this project on GitHub first, then host it on Streamlit. The public discovery-engine link and the public MVP link both come from that Streamlit app.

Rules you must keep
- Never collect UPI IDs, phone numbers, bank details, payment screenshots or names of people in a respondent's group. Never scrape logged-in pages or the apps.
- Never invent survey answers, test results or labels. The Evidence Log and mentors check this.
- No reminders, no money rewards or gamification, no change to payments or UPI.
- Never commit API keys, survey CSVs, sign-up sheets, or any private contact details to GitHub.

The plan, the deck and the Evidence Log are kept by the person helping you. You will be sent the finished deck and Evidence Log as files on Fri 1 Jan morning.

In this folder: setup_and_collect.bat / .sh, messages.txt, test_session_guide.docx, app.py (Streamlit host), engine/ (discovery engine), standalone/ (older Cloudflare files, not used in this plan). Survey form scripts stay in the folder and stay paused.

Survey work is paused. The existing form and Google Sheets stay as they are: Survey responses (PhonePe project) and Chat sign-ups (private, PhonePe project). Do not resend, rewrite, or download that survey until survey work resumes. engine/items.jsonl is public Splitwise Play Store review text, not survey answers. Do not upload either Google Sheet or CSV to GitHub.

## Where things stand on Thu 24 Dec, 10 PM IST

- Product is Splitwise.
- Collected: 400 Splitwise Play Store reviews. No blogs, Reddit, or YouTube.
- Tagging is paused at 22 of 400. 378 still need Groq API tagging.
- Golden set: 20 Splitwise reviews are ready to label. Hand labels are not done yet.
- Survey stays paused. Do not use old PhonePe survey counts.

## Remaining tasks from now
1. Finish Groq API tagging of the 400 Splitwise reviews. This is paused at 22 of 400. Needs GROQ_API_KEY.
2. Hand-label the 20 golden Splitwise reviews.
3. After tagging and labels, compare the golden set and check 3 draft corrections. Keep engine/brief_question_tracker.md updated: each brief question stays Answered, Partial, or Not answered.
4. Agree the working segment, host Streamlit, and book 3 MVP tests.
5. Run T1, T2 and T3.
6. Check the deck, export the PDF, open the evidence links, and submit by Sun 3 Jan, 8 PM IST.
Survey stays paused.

## Schedule (IST)

### Step 1. Create both Google Forms
Paused. Leave the existing form and sheets as they are. Do not create a new survey while discovery-engine work is in progress.

### Step 2. Share both links
Paused. Do not resend the survey while discovery-engine work is in progress.

### Step 3. Collect public items
Done on Thu 24 Dec. 400 Splitwise Play Store reviews are in engine/items_raw.jsonl and engine/items.jsonl.
1. Do not recollect unless asked. A new collect can change review text and ids.
2. Collection uses Splitwise Play Store reviews only. No Reddit, YouTube, or blog keys are needed.
3. This step collected public text only. It did not collect survey answers.

### Step 4. Deploy the project to GitHub
The GitHub repo already exists from earlier work. Local Splitwise files are not pushed yet.
1. Do not create a second repository.
2. Do not push until you are asked. When you do push, include app.py, requirements.txt, README.md, engine/, and engine/items.jsonl.
3. Do not upload .streamlit/secrets.toml, any API key, responses.csv, the survey sheet, the sign-up sheet, or golden_labels.json.
4. Streamlit hosting in step 10 will use this same repository.

### Step 5. Tag the 400 reviews with the Groq API
Thu 24 Dec night through Fri 25 Dec
This step is still open. 22 of 400 Splitwise reviews are tagged. 378 remain. Tagging is paused.
1. Keep GROQ_API_KEY set. Do not put the key in GitHub.
2. Tagging uses prompt v7-splitwise and writes engine/tagged.jsonl.
3. If Groq rate-limits, the run waits and continues. Do not start a second tagging job while one is already running.
4. This step is done when tagged.jsonl has 400 Splitwise review rows.
5. You do not paste reviews into a chat for this step. The Groq API does the tagging.

### Step 6. Hand-label 20 items, blind
Fri 25 Dec, 7 PM, 30 min
The golden set is 20 Splitwise Play Store reviews. Label these 20 by hand. Do not reuse old PhonePe-era labels.
1. Open engine/golden_labeller.html in your browser. The file is already in the engine folder.
2. Label all 20 items by hand. Each item includes about_shared_expense, then group_type, journey_stage, settle_channel, role, barriers, is_complaint. About 90 seconds per item.
3. Tick Done with this item after each one.
4. Click Download. Save the file as engine/golden_labels.json.
5. Send golden_labels.json back.
6. Do not look at any AI tags first. The golden set is a blind check.
7. Do not commit golden_labels.json to the public GitHub repo.

### Step 7. Check 3 draft corrections
Sat 26 Dec, 7 PM, 10 min
1. Groq API tagging and your 20 labels must already be done, and engine/golden_report.html must exist. If a key is needed, set GROQ_API_KEY. Do not change golden_labels.json to match the engine.
2. You get golden_report.html and 3 draft corrections taken from the disagreements between your labels and the engine.
3. Open each correction next to the original item text.
4. Fix the wording so it matches what the item actually says.
5. Reply OK only after all 3 are true to the items.
Old PhonePe-era draft corrections do not apply to this Splitwise set.

### Step 8. Close the survey and download CSV
Paused until survey work resumes. Do not download or analyse the survey CSV yet.

### Step 9. Agree the working segment
Sun 27 Dec, 10 AM, 10 min
Survey counts are not used while the survey is paused.
1. The working segment is people who used Splitwise for a shared group expense in the last 3 months.
2. Agree that segment, or change it and say why.
3. Reply with the segment you will use for the 3 MVP tests.

### Step 10. Host on Streamlit and book 3 tests
Mon 28 Dec, 11 AM, 25 min
1. Confirm the GitHub repo from step 4 is public and contains app.py and requirements.txt.
2. Open https://share.streamlit.io and sign in with the same GitHub account.
3. Create a new app from that repository. Branch: main. Main file: app.py.
4. Get a free Groq key: open https://console.groq.com, sign in, open API Keys, click Create API Key, and copy it.
5. In Streamlit secrets add GROQ_API_KEY. Do not put the key in GitHub. Example:
   GROQ_API_KEY = "paste-your-key-here"
6. Deploy. Open the printed Streamlit URL.
7. Open Discovery engine and confirm the Splitwise reviews load. This URL is the discovery-engine test link.
8. Open Settle-Up Brief, click Fill with a made-up example, then Make my settle-up brief.
9. Make a brief from 2 notes of your own. If a read fails, try again with clearer amounts and first names.
10. Send the Streamlit URL back.
11. Pick 3 people from the chosen segment. Book them with the TEST SLOT MESSAGE in messages.txt for Tue 29 Dec, Wed 30 Dec and Thu 31 Dec, all at 7 PM.

### Step 11. MVP test T1
Tue 29 Dec, 7 PM, 20 min
1. Open the Streamlit URL from step 10, then open test_session_guide.docx.
2. Read the consent line first. Wait for a yes.
3. Ask them to paste notes about one real recent Splitwise shared expense into Settle-Up Brief and make the brief. Use first names only.
4. Say nothing while they use it. Note where they hesitate or get stuck.
5. Ask the 3 questions in the guide.
6. Fill the T1 observation row straight after, with no names, and send it the same night.

### Step 12. MVP test T2
Wed 30 Dec, 7 PM, 20 min
1. Repeat step 11 with a second person from the chosen segment, on the same Streamlit URL.
2. Use a different real recent expense.
3. Send the T2 observation row straight away.

### Step 13. MVP test T3
Thu 31 Dec, 7 PM, 20 min
1. Repeat step 11 with a third person from the chosen segment, on the same Streamlit URL.
2. Send the T3 observation row straight away.
3. After these three tests, nothing more is needed from the sessions. The next iteration and the slide are written from these rows.

### Step 14. Check the deck is true
Fri 1 Jan, 2 PM, 15 min
1. You receive the finished deck and Evidence Log as files.
2. Skim both for anything that is not true to what you did: labels, corrections, segment, GitHub URL, Streamlit URL, and the 3 tests.
3. Reply with any line that must be corrected before export.

### Step 15. Export the PDF
Sat 2 Jan, 4 PM, 15 min
1. Export the deck as PDF named NL_Splitwise.
2. 10 slides max. Text at least 14pt. No name on any slide. File under 40 MB.
3. Slide titles should state the key message of the slide.
4. The deck must link the GitHub repository, the Streamlit discovery engine, the Streamlit MVP, and the Evidence Log. Add the survey link only if survey work has resumed.

### Step 16. Open every evidence link privately
Sat 2 Jan, 4 PM, 10 min
1. Set the Evidence Log and every linked doc to anyone with the link can view.
2. Open each link in a private window and confirm it loads without asking you to request access.
3. Check the GitHub repo is public.
4. Check the Streamlit app opens, Discovery engine loads, and Settle-Up Brief can make a brief from the made-up example.
5. Linked artefacts include the GitHub repo, the Streamlit discovery engine, the Streamlit MVP, and the Evidence Log. Include the survey only if survey work has resumed.

### Step 17. Submit
Sun 3 Jan, by 8 PM, 5 min
1. Submit the PDF and the required links: discovery engine, MVP, Evidence Log.
2. Official deadline remains Sun 10 Jan 2027, 3:59 PM IST. This plan submits 7 days early.

## Only you can do
Labelling the 20 items, spotting the AI corrections, agreeing the segment, hosting on Streamlit, the 3 tests, the deck check, PDF export, and the final link check. Groq API tagging of the 400 reviews is remaining work and is run for you while GROQ_API_KEY is set. Survey sharing stays paused for now. GitHub push waits until you ask.
