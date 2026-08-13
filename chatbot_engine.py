import random
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from faq_data import FAQS

# Download required NLTK data (only runs once, skips if already present)
for pkg, path in [("punkt_tab", "tokenizers/punkt_tab"),
                   ("stopwords", "corpora/stopwords"),
                   ("wordnet", "corpora/wordnet")]:
    try:
        nltk.data.find(path)
    except LookupError:
        nltk.download(pkg, quiet=True)


# ---------------------------------------------------------
# Small talk: rule-based, checked before FAQ matching.
# Keys are exact-match phrases (after lowercasing/punctuation removal).
# ---------------------------------------------------------
SMALL_TALK = {
    "greeting": {
        "triggers": {
            "hi", "hello", "hey", "hiya", "heya", "yo",
            "good morning", "good afternoon", "good evening",
            "hi there", "hello there", "hey there", "greetings",
        },
        "responses": [
            "Hello! How can I help you today?",
            "Hi there! What can I help you with?",
            "Hey! Ask me anything about your order, shipping, returns, or your account.",
        ],
    },
    "how_are_you": {
        "triggers": {
            "how are you", "how are you doing", "how's it going",
            "hows it going", "what's up", "whats up",
        },
        "responses": [
            "I'm doing great, thanks for asking! How can I help you today?",
            "All good on my end! What can I help you with?",
        ],
    },
    "thanks": {
        "triggers": {
            "thanks", "thank you", "thx", "thankyou",
            "appreciate it", "thanks a lot", "thank you so much",
        },
        "responses": [
            "You're welcome! Let me know if there's anything else I can help with.",
            "Happy to help! Anything else you'd like to know?",
        ],
    },
    "farewell": {
        "triggers": {
            "bye", "goodbye", "see you", "see ya", "take care",
            "farewell", "cya", "later",
        },
        "responses": [
            "Goodbye! Have a great day.",
            "Take care! Feel free to come back if you have more questions.",
        ],
    },
}


def _normalize(text: str) -> str:
    """Lowercase and strip punctuation/extra whitespace for exact-match checks."""
    text = text.lower().strip()
    text = text.translate(str.maketrans("", "", string.punctuation))
    return " ".join(text.split())


def _match_small_talk(user_question: str):
    """Returns a small-talk response string if the input matches a known
    trigger phrase, otherwise None."""
    normalized = _normalize(user_question)
    for category in SMALL_TALK.values():
        if normalized in category["triggers"]:
            return random.choice(category["responses"])
    return None


class FAQChatbot:
    SIMILARITY_THRESHOLD = 0.25  # below this, treat as "no good match found"

    def __init__(self, faqs=None):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words("english"))

        self.faqs = faqs if faqs is not None else FAQS
        self.faq_questions = [q for q, a in self.faqs]
        self.faq_answers = [a for q, a in self.faqs]

        processed_faqs = [self._preprocess(q) for q in self.faq_questions]
        self.vectorizer = TfidfVectorizer()
        self.faq_vectors = self.vectorizer.fit_transform(processed_faqs)

    def _preprocess(self, text: str) -> str:
        text = text.lower()
        text = text.translate(str.maketrans("", "", string.punctuation))
        tokens = nltk.word_tokenize(text)
        tokens = [
            self.lemmatizer.lemmatize(t)
            for t in tokens
            if t not in self.stop_words and t.strip()
        ]
        return " ".join(tokens)

    def get_response(self, user_question: str) -> dict:
        """
        Returns a dict with the answer, the matched FAQ question,
        the similarity score, and whether a confident match was found.
        Small talk (greetings/thanks/farewells) is checked first.
        """
        small_talk_reply = _match_small_talk(user_question)
        if small_talk_reply:
            return {
                "answer": small_talk_reply,
                "matched_question": None,
                "score": 1.0,
                "matched": True,
                "small_talk": True,
            }

        processed_input = self._preprocess(user_question)
        if not processed_input.strip():
            return {
                "answer": "Could you rephrase your question?",
                "matched_question": None,
                "score": 0.0,
                "matched": False,
                "small_talk": False,
            }

        input_vector = self.vectorizer.transform([processed_input])
        similarities = cosine_similarity(input_vector, self.faq_vectors)[0]

        best_idx = int(similarities.argmax())
        best_score = float(similarities[best_idx])

        if best_score < self.SIMILARITY_THRESHOLD:
            return {
                "answer": "Sorry, I don't have an answer for that. Could you try rephrasing your question?",
                "matched_question": None,
                "score": round(best_score, 3),
                "matched": False,
                "small_talk": False,
            }

        return {
            "answer": self.faq_answers[best_idx],
            "matched_question": self.faq_questions[best_idx],
            "score": round(best_score, 3),
            "matched": True,
            "small_talk": False,
        }

    def list_faqs(self):
        """Return all FAQ questions, used to populate suggestion chips in the UI."""
        return self.faq_questions