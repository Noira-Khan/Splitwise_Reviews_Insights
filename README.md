# Splitwise project

Student Growth PM project on why some shared expenses settle within 7 days and others stay open.

Product under study: Splitwise. Public evidence comes from Splitwise Play Store reviews.

The discovery engine and the Settle-Up Brief MVP are separate apps.

Public hosting path:
1. Push this folder to a public GitHub repository.
2. Host `app.py` on Streamlit Community Cloud for the discovery engine.
3. Host `mvp_app.py` as a second Streamlit app for the Settle-Up Brief MVP.

Do not commit API keys, survey CSVs, sign-up sheets, UPI IDs, phone numbers, or payment screenshots.

## Local run

```
pip install -r requirements.txt
streamlit run app.py
streamlit run mvp_app.py --server.port 8502
```

`app.py` opens the discovery engine. `mvp_app.py` opens the Settle-Up Brief.

## Streamlit Cloud

Discovery engine:
1. Go to https://share.streamlit.io and sign in with GitHub.
2. New app, pick this repository, branch `main`, main file `app.py`.
3. Deploy. The public URL is the discovery-engine link.

Settle-Up Brief MVP:
1. Create a second Streamlit app from the same repository.
2. Main file: `mvp_app.py`.
3. In app secrets, add `GROQ_API_KEY`. Get a free key at https://console.groq.com/keys.
4. Deploy. The public URL is the MVP link.

The Settle-Up Brief needs that Groq key. The discovery-engine page can open without it.

## What stays private

Survey work is paused. The existing Google Sheets from the earlier form stay in Drive and stay off GitHub:

- Google Sheet `Survey responses (PhonePe project)`
- Google Sheet `Chat sign-ups (private, PhonePe project)`
- Any downloaded survey or sign-up CSV
