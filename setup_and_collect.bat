@echo off
REM Windows: double-click this file. Installs what is needed and collects public Splitwise Play Store reviews.
cd /d "%~dp0engine"
python -m pip install --quiet --user jsonschema google-play-scraper requests beautifulsoup4 pandas
python collect.py playstore
echo Done. Collect wrote engine\items_raw.jsonl and engine\items.jsonl. Send those files (and manual_items.txt if you made one) to the person helping you.
pause
