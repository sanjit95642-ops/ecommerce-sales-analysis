#!/bin/bash
# Downloads the data, sets up, and starts the dashboard. Run with: bash run.sh
set -e
curl -fL -o archive.zip https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce
unzip -o archive.zip -d data
pip install -r requirements.txt
python load_data.py
streamlit run app.py
