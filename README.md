# Splitwise project

Student Growth PM project on why some shared expenses settle within 7 days and others stay open.

Product under study: Splitwise. Public evidence comes from Splitwise Play Store reviews.

The discovery engine and the MVP are separate apps.

Public hosting path:
1. Push this folder to a public GitHub repository.
2. Host `app.py` on Streamlit Community Cloud for the discovery engine.
3. Host `mvp_app.py` as a second Streamlit app for the MVP.

Do not commit API keys, survey CSVs, sign-up sheets, UPI IDs, phone numbers, or payment screenshots.

## Local run

```
pip install -r requirements.txt
streamlit run app.py
streamlit run mvp_app.py --server.port 8502
```

`app.py` opens the discovery engine. `mvp_app.py` opens the MVP.

Local links:
- Discovery engine: http://localhost:8501
- MVP: http://localhost:8502
- AI Evidence Log on the discovery engine: http://localhost:8501/?view=evidence
- AI Evidence Log on the MVP: http://localhost:8502/?view=evidence

## Streamlit Cloud

Discovery engine:
1. Go to https://share.streamlit.io and sign in with GitHub.
2. New app, pick this repository, branch `main`, main file `app.py`.
3. Deploy. The public URL is the discovery-engine link. Add `GROQ_API_KEY` in that app's secrets if mentors should tag new text.

MVP:
1. Create a second Streamlit app from the same repository.
2. Main file: `mvp_app.py`.
3. In app secrets, add `GROQ_API_KEY`. Get a free key at https://console.groq.com/keys.
4. Deploy. The public URL is the MVP link.

The MVP needs that Groq key. The discovery-engine page can open without it, but tagging new text on that page needs the same `GROQ_API_KEY`.

## What stays private

Survey rows, golden labels, and API keys stay off GitHub:

- `Survey responses.xlsx` and any survey or sign-up CSV
- `engine/golden_labels.json`
- `.streamlit/secrets.toml`
- Google Sheet `Chat sign-ups (private, PhonePe project)`

Public files include survey aggregates, tagged public reviews, the golden compare report, and `engine/evidence_log.md`.
