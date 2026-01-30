import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix

def evaluate_model():
    print("Loading resources for evaluation...")
    try:
        df = pd.read_csv('dataset.csv')
        model = joblib.load('model/nb_model.pkl')
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please ensure dataset.csv exists and you have run train_classifier.py.")
        return

    X = df['text']
    y = df['category']

    # Must use same split as training to ensure test set wasn't seen
    # In a real pipeline, test set should be separate file, but here we reproduce the split
    _, X_test, _, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print("Running predictions on test set...")
    y_pred = model.predict(X_test)
    
    print("\nModel Performance Evaluation:")
    print("-" * 30)
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

if __name__ == "__main__":
    evaluate_model()
