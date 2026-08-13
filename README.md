# FAQ Chatbot

A web-based chatbot that matches user questions to the closest FAQ using NLTK preprocessing and TF-IDF + cosine similarity. Built with Flask.

## How It Works

1. User's question is preprocessed (lowercased, tokenized, stopwords removed, lemmatized) using **NLTK**
2. Compared against all FAQ questions using **TF-IDF + cosine similarity** (scikit-learn)
3. Best match returned as the answer, if similarity is above a confidence threshold
4. Greetings/thanks/farewells are handled separately via simple rule-based matching (short phrases like "hi" don't work well with cosine similarity)

## Project Structure

```
faq_chatbot/
├── app.py                # Flask backend + API
├── chatbot_engine.py      # NLP preprocessing + matching logic
├── faq_data.py             # FAQ dataset (edit this to change topic)
├── requirements.txt
├── templates/index.html    # Chat UI
└── static/css, static/js   # Styling + frontend logic
```

## Setup & Run

```bash
cd faq_chatbot
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

First run downloads a few small NLTK datasets automatically (needs internet once).

## Customizing

Edit the `FAQS` list in `faq_data.py` to change the topic — no other file needs to change.

## Troubleshooting

- **Module not found** → run `pip install -r requirements.txt` again, check venv is active
- **Port in use** → change `port=5000` in `app.py`
- **Always "no match"** → lower `SIMILARITY_THRESHOLD` in `chatbot_engine.py`
