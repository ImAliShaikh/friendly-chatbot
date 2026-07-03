import os  # type: ignore
import pandas as pd  # type: ignore
from sklearn.model_selection import train_test_split  # type: ignore
from sklearn.feature_extraction.text import TfidfVectorizer  # type: ignore
from sklearn.linear_model import LogisticRegression  # type: ignore
from sklearn.pipeline import Pipeline  # type: ignore
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix  # type: ignore
import joblib  # type: ignore
import re  # type: ignore

# Custom Roman Urdu Stop Words
ROMAN_URDU_STOP_WORDS = {
    "ko", "aur", "ka", "ki", "ke", "k", "yeh", "woh", "he", "hai", "hain",
    "mai", "mein", "bhi", "jo", "to", "is", "hi", "se", "sy", "par", "per",
    "ab", "kar", "kr", "kya", "tha", "thi", "they", "ga", "gi", "ge", "h",
    "ho", "hu", "hun", "tha", "sab", "hi", "he", "it", "or", "na", "ne",
    "me", "us", "un", "wo", "tu", "tum", "aap", "hum", "humein", "apne"
}


def clean_text(text):
    if not isinstance(text, str):
        return ""
    # Lowercase
    text = text.lower()
    # Remove URLS
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    # Remove HTML tags
    text = re.sub(r'<.*?>', '', text)
    # Remove punctuation & numbers (keep alphabets and spaces)
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    # Tokenize and remove stop words
    words = text.split()
    cleaned_words = [w for w in words if w not in ROMAN_URDU_STOP_WORDS]
    return " ".join(cleaned_words)


def train_sentiment_model(dataset_path, save_model_path):
    print(f"Loading dataset from: {dataset_path}")
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Dataset not found at {dataset_path}")

    # Read TSV dataset
    # The dataset has sentiment in column 0 and review in column 1
    data = []
    with open(dataset_path, "r", encoding="utf-8-sig") as f:
        for idx, line in enumerate(f):
            parts = line.strip().split("\t")
            if len(parts) >= 2:
                sentiment = parts[0].strip().lower()
                text = parts[1].strip()
                # Normalize BOM or corrupted label
                if "neg" in sentiment:
                    sentiment = "neg"
                elif "pos" in sentiment:
                    sentiment = "pos"
                else:
                    # Skip invalid labels
                    continue
                data.append((sentiment, text))
            else:
                # Handle cases where tab is missing but has content
                pass

    df = pd.DataFrame(data, columns=["sentiment", "text"])
    print(f"Loaded {len(df)} valid records.")
    print("Class distribution:\n", df["sentiment"].value_counts())

    # Clean text
    print("Preprocessing text...")
    df["cleaned_text"] = df["text"].apply(clean_text)

    # Filter empty reviews after cleaning
    df = df[df["cleaned_text"] != ""]

    X = df["cleaned_text"]
    y = df["sentiment"]

    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)

    # Create Pipeline with TF-IDF Vectorizer (unigram & bigrams) and Logistic
    # Regression
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.95)),
        ('clf', LogisticRegression(C=2.0, max_iter=1000, random_state=42))
    ])

    print("Training Logistic Regression model...")
    pipeline.fit(X_train, y_train)

    # Predictions and Evaluation
    y_pred = pipeline.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Test Accuracy: {accuracy:.4f}")
    print("\nClassification Report:\n", classification_report(y_test, y_pred))
    print("\nConfusion Matrix:\n", confusion_matrix(y_test, y_pred))

    # Save model
    print(f"Saving model to: {save_model_path}")
    joblib.dump(pipeline, save_model_path)
    print("Model saved successfully!")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_file = os.path.join(base_dir, "..", "Dataset 11000 Reviews.tsv")
    model_output = os.path.join(base_dir, "roman_urdu_sentiment_model.joblib")

    train_sentiment_model(dataset_file, model_output)
