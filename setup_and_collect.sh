#!/bin/sh
# Mac/Linux: installs what is needed and collects public Splitwise Play Store reviews. Run from this folder: sh setup_and_collect.sh
cd "$(dirname "$0")/engine" || exit 1
python3 -m pip install --quiet --user jsonschema google-play-scraper requests beautifulsoup4 pandas
python3 collect.py playstore
echo "Done. Collect wrote engine/items_raw.jsonl and engine/items.jsonl. Send those files (and manual_items.txt if you made one) to the person helping you."
