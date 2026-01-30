import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix

def train_and_evaluate():
    print("Loading dataset...")
    try:
        df = pd.read_csv('dataset.csv')
    except FileNotFoundError:
        print("dataset.csv not found!")
        return

    # Check balance
    print("Class distribution:")
    print(df['category'].value_counts())

    X = df['text']
    y = df['category']

    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # Pipeline
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english', max_features=1000)),
        ('clf', MultinomialNB())
    ])

    # Grid Search for Hyperparameter Tuning
    parameters = {
        'tfidf__ngram_range': [(1, 1), (1, 2)],
        'clf__alpha': [1.0, 0.5, 0.1]
    }

    grid_search = GridSearchCV(pipeline, parameters, cv=5, n_jobs=-1, verbose=1)
    
    print("Training Naive Bayes Model...")
    grid_search.fit(X_train, y_train)

    best_model = grid_search.best_estimator_
    print(f"Best Parameters: {grid_search.best_params_}")

    # Evaluate NB
    print("\nNaive Bayes Evaluation:")
    y_pred = best_model.predict(X_test)
    print(classification_report(y_test, y_pred))
    
    # Baseline comparison (Logistic Regression)
    print("\nBaseline (Logistic Regression) Evaluation:")
    baseline_pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(stop_words='english', max_features=1000)),
        ('clf', LogisticRegression(random_state=42))
    ])
    baseline_pipeline.fit(X_train, y_train)
    y_pred_bl = baseline_pipeline.predict(X_test)
    print(classification_report(y_test, y_pred_bl))

    # Persist best model
    print("Saving best model to model/nb_model.pkl")
    joblib.dump(best_model, 'model/nb_model.pkl')

    # Confusion Matrix Plot (Optional, just saving valid matrix)
    cm = confusion_matrix(y_test, y_pred)
    print("Confusion Matrix:\n", cm)

if __name__ == "__main__":
    train_and_evaluate()
