# Splitwise Discovery

Open Splitwise_Research_Dashboard.html directly in Chrome. Select Discovery → Test your own text. No server or key is needed for the local classifier. Only use anonymous review text.

The local classifier uses TF-IDF weighted nearest neighbours from 400 reviewed examples and illustrative phrases for underrepresented classes. Five or fewer matches vote on relevance and barriers. Explicit phrases for blocked expense entry and social discomfort can contribute independent tags. Other phrase rules suggest a few extra fields. Other fields default to unknown, false or empty. Treat every prediction as a low-confidence draft. The illustrative phrases are excluded from study counts. No accuracy estimate is available for this local mode.

The built-in language model option is available on compatible Chrome installations. Select Chrome built-in AI for an optional second opinion. The local classifier always runs first and provides editable tags immediately. The AI check can be cancelled and stops waiting after 20 seconds. Select Use Chrome AI tags to replace local tags with the model response. It can require a download and uses English text. Groq is an optional separate LLM. The personal HTML sends requests directly to Groq only when that option is selected. Never distribute a file containing your key.

For Streamlit install requirements.txt and run streamlit run discovery_app.py. Add GROQ_API_KEY in Streamlit secrets for hosted Groq analysis. Test your own text uses the Groq text model when the key is configured and falls back to a clear message when it is missing; trial tags stay in the browser session and are not saved. The tag_items.py script and schema remain available for batch tagging.

The Evidence tab starts with all active records. Choose Original AI or After review, then filter the sample. Saved replay links select the corresponding stage. Original tags are retained for the audit. Explanations interpret saved labels, available text and accepted changes. The study does not contain the model's internal reasoning. Session changes reset on refresh.

## Navigation

Five saved reviews feature each day using the Indian calendar date at page load. The same five appear in the same order for all new visitors that day. The 20-review menu, arrows and Shuffle let visitors explore at their own pace. Choosing Shuffle repeatedly draws without replacement until the deck is exhausted.

Direct links use #survey, #survey-questions, #survey-open, #survey-upi, #evidence, #evidence-entry, #audit, #workflow or #review- followed by a saved review ID. Append the fragment to the local or deployed dashboard URL. The questionnaire shows the original survey questions without personal responses. Back to saved review keeps the visitor’s choice while they navigate this page. Browser reloads start a new session.

Use #problem to link to the problem statement and #survey-cases for six case summaries. This copy revises the research priorities after a Splitwise-only survey cross-tab. The problem statement is a hypothesis.

## Discovery findings

Open Splitwise_Discovery_Findings.html or run the Streamlit app. The new Findings tab links directly using #research and #question-1 through #question-10. Streamlit also supports ?view=research. The Findings tab uses the frozen study sample and the three reviewed edits. The comparison table reads only aggregate survey counts from study.json.

To check the survey aggregates locally, run python survey_counts.py "path/to/survey.xlsx" with openpyxl installed. The output should match study.json for the original workbook. Never put the survey workbook in a public repository. The dashboard downloads survey_answers_anonymous.csv, which has the same 43 answers with the Timestamp column removed. It also downloads the real golden_labeller.html and evidence_log.md files. The comparison code expects the original question order and answer choices. Update narrative text and recheck counts if the source changes. See audit.md for the counting rules.

## Shared Drive copies

The Survey tab links to the full survey sheet on Google Sheets (includes the Timestamp column). The Evidence tab links to the Google Doc copy of evidence_log.md. Both are Google Drive links and open in a browser. The local CSV and markdown downloads stay the same.
