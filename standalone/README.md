# Public hosting: GitHub first, then Streamlit

The discovery engine and the Settle-Up Brief MVP are separate Streamlit apps.

## A. Streamlit from GitHub (use this)

1. Push this project to a public GitHub repository. Do not upload API keys, survey CSVs or sign-up sheets.
2. Open https://share.streamlit.io and sign in with GitHub.
3. Create the discovery-engine app from that repository. Main file: `app.py`.
4. Create a second app from the same repository. Main file: `mvp_app.py`.
5. In the MVP app secrets add:
   `GROQ_API_KEY = "your-key"`
6. Deploy both. Open the printed URLs.
7. Open the discovery engine and confirm the collected items load.
8. Open Settle-Up Brief, click Fill with a made-up example, then Make my settle-up brief.
9. Make a brief from 2 notes of your own. Send the MVP Streamlit URL back.

Limits: Streamlit Cloud needs the Groq key for the MVP. Say in the deck that the hosted MVP uses Groq. Nothing the visitor types is stored. The page never contacts anyone and never moves money.

## B. Older Cloudflare Worker (not used in the current plan)

The `standalone/` Worker files are still in the folder. The current plan uses GitHub plus two Streamlit apps, not Wrangler.
