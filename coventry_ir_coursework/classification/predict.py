import pickle
import os

class Classifier:
    def __init__(self, model_path="classification/model.pkl"):
        self.model_path = model_path
        self.model = None
        self.load_model()

    def load_model(self):
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)
        else:
            print("Model not found. Please train first.")

    def predict(self, text):
        if not self.model:
            return None
        
        # Predict class
        prediction = self.model.predict([text])[0]
        
        # Get Probabilities
        probs = self.model.predict_proba([text])[0]
        classes = self.model.classes_
        
        confidence = max(probs)
        
        return {
            "category": prediction,
            "confidence": round(confidence, 4),
            "all_probs": dict(zip(classes, [round(p,4) for p in probs]))
        }

if __name__ == "__main__":
    base_dir = os.path.join(os.path.dirname(__file__), '..')
    model_loc = os.path.join(base_dir, "classification", "model.pkl")
    
    clf = Classifier(model_path=model_loc)
    res = clf.predict("The stock market is doing great")
    print(res)
