import os
import pickle
import nltk
from collections import defaultdict
import re

# Download NLTK data (if not already present)
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('tokenizers/punkt_tab')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.download('punkt_tab')
    nltk.download('stopwords')

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

class InvertedIndex:
    def __init__(self, index_file="index.pkl"):
        self.index_file = index_file
        self.index = defaultdict(list)  # { term: [(doc_id, tf), ...] }
        self.documents = {} # { doc_id: doc_metadata }
        self.doc_freqs = defaultdict(int) # { term: doc_frequency }
        
        # Load existing index if available
        if os.path.exists(self.index_file):
            self.load_index()

    def preprocess(self, text):
        """
        Tokenization, Lowercasing, Stop-word removal, Non-alphanumeric removal
        """
        # 1. Lowercase
        text = text.lower()
        
        # 2. Tokenize
        tokens = word_tokenize(text)
        
        # 3. Stop-word removal & filtering
        stop_words = set(stopwords.words('english'))
        cleaned_tokens = [
            t for t in tokens 
            if t.isalnum() and t not in stop_words
        ]
        
        return cleaned_tokens

    def add_document(self, doc_id, doc_content, doc_metadata):
        """
        Adds a document to the index.
        doc_content: Text to be indexed (e.g. title + authors)
        doc_metadata: Dict containing display info (title, year, etc.)
        """
        if doc_id in self.documents:
            print(f"Document {doc_id} already indexed.")
            return

        self.documents[doc_id] = doc_metadata
        tokens = self.preprocess(doc_content)
        
        # Calculate Term Frequency (TF) for this document
        term_counts = defaultdict(int)
        for token in tokens:
            term_counts[token] += 1
            
        # Update Index
        for term, count in term_counts.items():
            self.index[term].append((doc_id, count))
            self.doc_freqs[term] += 1
            
        print(f"Indexed document: {doc_id}")

    def get_postings(self, term):
        """
        Returns the list of (doc_id, tf) for a given term.
        """
        return self.index.get(term, [])

    def save_index(self):
        """
        Persists the index and document store to disk using pickle.
        """
        with open(self.index_file, 'wb') as f:
            data = {
                "index": self.index,
                "documents": self.documents,
                "doc_freqs": self.doc_freqs
            }
            pickle.dump(data, f)
        print("Index saved to disk.")

    def load_index(self):
        """
        Loads the index from disk.
        """
        try:
            with open(self.index_file, 'rb') as f:
                data = pickle.load(f)
                self.index = data["index"]
                self.documents = data["documents"]
                self.doc_freqs = data["doc_freqs"]
            print("Index loaded from disk.")
        except Exception as e:
            print(f"Error loading index: {e}")
