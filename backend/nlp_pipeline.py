import re  # type: ignore
import spacy  # type: ignore
from spacy.tokens import Doc  # type: ignore
import numpy as np  # type: ignore
from sklearn.feature_extraction.text import TfidfVectorizer  # type: ignore
from sklearn.metrics.pairwise import cosine_similarity  # type: ignore
from sklearn.pipeline import Pipeline  # type: ignore
from sklearn.linear_model import LogisticRegression  # type: ignore
from rapidfuzz import process, fuzz  # type: ignore

# Initialize spaCy
try:
    nlp = spacy.load("en_core_web_sm")
except Exception:
    # Fallback to blank if load fails
    nlp = spacy.blank("en")

# Register custom spaCy Doc extensions to store our pipeline metadata
# (Inspired by doc.pyx native extension properties)
if not Doc.has_extension("corrected_text"):
    Doc.set_extension("corrected_text", default="")
if not Doc.has_extension("intent"):
    Doc.set_extension("intent", default="")
if not Doc.has_extension("intent_score"):
    Doc.set_extension("intent_score", default=0.0)

# Slang Dictionary for Spelling Correction (RapidFuzz)
SLANG_DICT = {
    "gonna": "going to",
    "wanna": "want to",
    "kinda": "kind of",
    "sorta": "sort of",
    "tbh": "to be honest",
    "idk": "I do not know",
    "pls": "please",
    "bc": "because",
    "fr": "for real"
}

# Predefined Reference QA Database removed. We now rely on LLM for dynamic responses.

# Set up Custom NER via spaCy EntityRuler
ruler = nlp.add_pipe("entity_ruler", before="ner")
patterns = [
    # Money & finance entities
    {"label": "FINANCE",
     "pattern": [{"LOWER": {"IN": ["salary",
                                   "bill",
                                   "pocket",
                                   "money",
                                   "paisa",
                                   "paise",
                                   "pesa",
                                   "rent",
                                   "udhaar",
                                   "qarz",
                                   "naukri",
                                   "job",
                                   "nokri"]}}]},
    # Stress/emotion entities
    {"label": "EMOTION",
     "pattern": [{"LOWER": {"IN": ["tension",
                                   "pareshan",
                                   "preshan",
                                   "depression",
                                   "sad",
                                   "rona",
                                   "ronay",
                                   "heavy",
                                   "chill"]}}]},
    # Local Organizations
    {"label": "LOCAL_ORG", "pattern": [
        {"LOWER": {"IN": ["ke", "k-electric", "ptcl", "wapda", "lesco", "ssgc"]}}]}
]
ruler.add_patterns(patterns)

# --- Rasa-inspired Intent Engine ---
# We define training data for 5 custom intents
INTENT_TRAINING_DATA = {
    "financial_stress": [
        "i do not have enough money", "my pocket money is tight", "my expenses are high",
        "i need to pay a bill", "my salary has not arrived", "i need to pay rent",
        "i need to pay school fees", "i need a loan", "i cannot manage my budget",
        "money problems", "saving issue", "no cash left", "how to earn money"
    ],
    "work_stress": [
        "i am exhausted from work", "my workload is too high", "my boss is stressing me out",
        "i have a headache from work", "i am overwhelmed at the office", "job stress",
        "i am tired from duty", "work is causing me stress"
    ],
    "academic_stress": [
        "i have exam pressure", "i am stressed about studying", "i did badly on my paper",
        "my marks are low", "my result was poor", "i cannot focus on studying",
        "i failed a test", "study stress", "exams are near", "i failed the test",
        "my teacher is strict", "marks problem"
    ],
    "greeting": [
        "hello", "hi", "good morning", "good afternoon", "how are you",
        "hello friend", "hey buddy", "what is up"
    ],
    "goodbye": [
        "bye", "goodbye", "see you later", "take care", "talk later"
    ],
    "chitchat": [
        "what is happening", "how is the weather", "tell me more", "what are you doing",
        "i am bored", "let us chat"
    ]
}


class RasaDialogueEngine:
    def __init__(self):
        # Prepare training data
        texts = []
        labels = []
        for label, sentences in INTENT_TRAINING_DATA.items():
            for sentence in sentences:
                texts.append(sentence)
                labels.append(label)

        # Train TF-IDF + LogisticRegression classifier
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            ('clf', LogisticRegression(C=5.0, random_state=42))
        ])
        self.pipeline.fit(texts, labels)

    def classify_intent(self, text: str):
        cleaned = text.lower().strip()

        # Rule-based overrides for high precision
        if any(w in cleaned for w in [
               "pocket money", "salary", "salary delayed", "udhaar", "bill", "paisa", "pese"]):
            return "financial_stress", 1.0
        if any(w in cleaned for w in [
               "exam", "paper", "fail", "result", "parhai", "marks"]):
            return "academic_stress", 1.0
        if any(w in cleaned for w in [
               "hello", "hi", "salam", "aoa", "alaikum"]):
            return "greeting", 1.0
        if any(w in cleaned for w in ["bye", "hafiz", "tata", "goodbye"]):
            return "goodbye", 1.0

        # ML pipeline prediction
        probs = self.pipeline.predict_proba([cleaned])[0]
        max_idx = np.argmax(probs)
        intent = self.pipeline.classes_[max_idx]
        score = probs[max_idx]

        return intent, float(score)


# Instantiate Dialogue Engine
rasa_engine = RasaDialogueEngine()


class RomanUrduNLPPipeline:
    def __init__(self):
        pass

    def correct_spelling(self, text: str):
        """Levenshtein Spelling and Slang Corrector using RapidFuzz."""
        words = text.split()
        corrected_words = []

        for w in words:
            w_lower = w.lower()
            # Clean punctuation from word for matching
            w_clean = re.sub(r'[^a-zA-Z]', '', w_lower)
            if not w_clean:
                corrected_words.append(w)
                continue

            # If word is exact match in slang dictionary, map it
            if w_clean in SLANG_DICT:
                corrected_words.append(SLANG_DICT[w_clean])
            else:
                # Fuzzy match using RapidFuzz Levenshtein Ratio
                # Only fuzzy match words longer than 3 characters to prevent short words like 'se' or 'hai' matching 'paisa' or 'parhai'
                if len(w_clean) > 3:
                    best_match = process.extractOne(
                        w_clean, SLANG_DICT.keys(), scorer=fuzz.ratio)
                    if best_match and best_match[1] >= 85:
                        matched_key = best_match[0]
                        corrected_words.append(SLANG_DICT[matched_key])
                    else:
                        corrected_words.append(w)
                else:
                    corrected_words.append(w)

        return " ".join(corrected_words)



    def process_text(self, text: str, age_group: str):
        """Runs the entire Roman Urdu NLP Pipeline on the text."""
        # 1. Spelling correction
        corrected = self.correct_spelling(text)

        # 2. Process via spaCy (Named Entities & token parsing)
        doc = nlp(corrected)
        doc._.corrected_text = corrected

        # 3. Intent detection
        intent, intent_score = rasa_engine.classify_intent(corrected)
        doc._.intent = intent
        doc._.intent_score = intent_score

        # Extract custom entities identified by spaCy
        entities = [{"text": ent.text, "label": ent.label_}
                    for ent in doc.ents]

        # 4. Context & Rule based routing removed. Only use LLM generation.
        routing_decision = "llm_generation"
        
        return {
            "original_text": text,
            "corrected_text": corrected,
            "intent": intent,
            "intent_confidence": intent_score,
            "entities": entities,
            "routing_decision": routing_decision
        }


# Instantiate main pipeline
pipeline_service = RomanUrduNLPPipeline()
