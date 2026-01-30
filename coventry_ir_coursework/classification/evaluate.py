import pandas as pd
import os
import numpy as np
from sklearn.model_selection import cross_val_predict
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
from sklearn.naive_bayes import MultinomialNB

def evaluate_model(data_path="classification/dataset.csv"):
    if not os.path.exists(data_path):
        print(f"Dataset not found at {data_path}")
        return

    df = pd.read_csv(data_path)
    X = df['text']
    y = df['label']

    text_clf = Pipeline([
        ('vect', CountVectorizer(stop_words='english')),
        ('tfidf', TfidfTransformer()),
        ('clf', MultinomialNB()),
    ])

    print("Performing 5-Fold Cross Validation...")
    y_pred = cross_val_predict(text_clf, X, y, cv=5)

    print("\nClassification Report:")
    print(classification_report(y, y_pred))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y, y_pred))

if __name__ == "__main__":
    base_dir = os.path.join(os.path.dirname(__file__), '..')
    dataset = os.path.join(base_dir, "classification", "dataset.csv")
    evaluate_model(dataset)
