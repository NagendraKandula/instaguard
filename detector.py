# detector.py

import requests
from config import HUGGINGFACE_API_TOKEN

HF_MODEL_URL = "https://api-inference.huggingface.co/models/unitary/toxic-bert"
headers = {"Authorization": f"Bearer {HUGGINGFACE_API_TOKEN}"}

def is_abusive(text):
    payload = {"inputs": text}
    res = requests.post(HF_MODEL_URL, headers=headers, json=payload)
    if res.status_code != 200:
        return False
    predictions = res.json()[0]
    for p in predictions:
        if p['label'].lower() in ['toxic', 'insult', 'threat', 'obscene'] and p['score'] > 0.7:
            return True
    return False
