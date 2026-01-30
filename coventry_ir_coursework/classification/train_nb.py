import pandas as pd
import pickle
import os
import sys
from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

def train_model(data_path="classification/dataset.csv", model_path="classification/model.pkl"):
    # Load dataset
    if not os.path.exists(data_path):
        print(f"Dataset not found at {data_path}")
        return

    df = pd.read_csv(data_path)
    
    # Basic check
    if 'text' not in df.columns or 'label' not in df.columns:
        print("CSV must have 'text' and 'label' columns.")
        return

    X = df['text']
    y = df['label']

    # Split (optional here, but good practice to see performance during train)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Build Pipeline
    text_clf = Pipeline([
        ('vect', CountVectorizer(stop_words='english')),
        ('tfidf', TfidfTransformer()),
        ('clf', MultinomialNB()),
    ])

    # Train
    print("Training model...")
    text_clf.fit(X_train, y_train)

    # Evaluate on holdout
    predicted = text_clf.predict(X_test)
    print(f"Validation Accuracy: {accuracy_score(y_test, predicted):.4f}")

    # Retrain on FULL dataset for final production model
    text_clf.fit(X, y)
    
    # Save
    with open(model_path, 'wb') as f:
        pickle.dump(text_clf, f)
    
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    # Fix path if run from root
    base_dir = os.path.join(os.path.dirname(__file__), '..')
    dataset = os.path.join(base_dir, "classification", "dataset.csv")
    model = os.path.join(base_dir, "classification", "model.pkl")
    
    train_model(dataset, model)
