import os
import sys
from flask import Flask, render_template, request, jsonify

# Ensure local modules can be imported
# We assume app.py is run from the project root or we fix path here
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from search.query_processor import QueryProcessor
from classification.predict import Classifier

app = Flask(__name__)

# Global instances
# In a production app, we might lazy load or use application context
# For coursework, global load on startup is fine.
qp = None
clf = None

def init_system():
    global qp, clf
    print("Initializing system components...")
    
    # Initialize Search
    # Check if index exists first
    index_path = os.path.join(os.path.dirname(__file__), '../index/index.pkl')
    if os.path.exists(index_path):
        qp = QueryProcessor(index_file=index_path)
    else:
        print("Warning: Index file not found. Search may not work.")

    # Initialize Classifier
    model_path = os.path.join(os.path.dirname(__file__), '../classification/model.pkl')
    if os.path.exists(model_path):
        clf = Classifier(model_path=model_path)
    else:
        print("Warning: Classification model not found. Please train first.")
    
    print("Initialization complete.")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/search', methods=['GET'])
def search_handler():
    query = request.args.get('q', '')
    if not query:
        return render_template('index.html', error="Please enter a search query.")
    
    if not qp:
        return render_template('index.html', error="Search engine not initialized (Index missing).")

    results = qp.process(query)
    
    # Optional: Grouping
    group_by = request.args.get('group', 'none')
    if group_by in ['year', 'authors']:
        grouped_results = qp.group_results(results, by=group_by)
        return render_template('index.html', query=query, grouped_results=grouped_results, group_by=group_by)
        
    return render_template('index.html', query=query, results=results)

@app.route('/classify', methods=['POST'])
def classify_handler():
    text = request.form.get('text', '')
    if not text:
        return jsonify({'error': 'No text provided'})
        
    if not clf:
        return jsonify({'error': 'Classifier not initialized (Model missing).'})

    result = clf.predict(text)
    return jsonify(result)

if __name__ == '__main__':
    init_system()
    app.run(debug=True, port=5000)
