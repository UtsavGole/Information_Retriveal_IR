import joblib
import sys

def predict_text():
    model_path = 'model/nb_model.pkl'
    try:
        model = joblib.load(model_path)
    except FileNotFoundError:
        print(f"Model not found at {model_path}. Please run train_classifier.py first.")
        return

    print("Topic Classifier Loaded.")
    print("Enter text to classify (type 'exit' to quit).")

    while True:
        try:
            text = input("\nText: ")
            if text.lower() in ['exit', 'quit']:
                break
            
            # Predict
            prediction = model.predict([text])[0]
            start_probs = model.predict_proba([text])[0]
            classes = model.classes_
            
            print(f"Predicted Category: {prediction}")
            print("Confidence Scores:")
            for cls, prob in zip(classes, start_probs):
                print(f"  {cls}: {prob:.4f}")
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    predict_text()
