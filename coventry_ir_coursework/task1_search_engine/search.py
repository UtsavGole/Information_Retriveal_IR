import pickle
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from nltk.corpus import wordnet
from utils import get_db_connection, setup_logger
from preprocessing import TextPreprocessor

logger = setup_logger('search')

class SearchEngine:
    def __init__(self):
        self.index_file = 'data/index.pkl'
        self.preprocessor = TextPreprocessor()
        self.data = self._load_index()
        self.conn = get_db_connection()

    def _load_index(self):
        try:
            with open(self.index_file, 'rb') as f:
                return pickle.load(f)
        except FileNotFoundError:
            logger.error("Index file not found. Please run indexer.py first.")
            return None

    def expand_query(self, query):
        """
        Simple query expansion using WordNet synonyms.
        """
        tokens = query.split()
        expanded_tokens = set(tokens)
        
        for token in tokens:
            for syn in wordnet.synsets(token):
                for lemma in syn.lemmas():
                    expanded_tokens.add(lemma.name().replace('_', ' '))
                    
        return " ".join(expanded_tokens)

    def search(self, query, top_k=5):
        if not self.data:
             print("Index not loaded.")
             return []

        # 1. Expand Query
        expanded_query = self.expand_query(query)
        # logger.info(f"Expanded query: {expanded_query}")

        # 2. Preprocess
        processed_query = self.preprocessor.preprocess(expanded_query, stem=True)
        
        # 3. Vectorize
        query_vec = self.data['vectorizer'].transform([processed_query])
        
        # 4. Cosine Similarity
        # cosine_similarity returns shape (1, n_docs)
        sim_scores = cosine_similarity(query_vec, self.data['tfidf_matrix']).flatten()
        
        # 5. Rank
        # Get top K indices
        top_indices = sim_scores.argsort()[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            score = sim_scores[idx]
            if score > 0.0: # Filter zero relevance
                doc_id = self.data['doc_ids'][idx]
                doc_details = self.get_doc_details(doc_id)
                if doc_details:
                    results.append({
                        'score': score,
                        **doc_details
                    })
        return results

    def get_doc_details(self, doc_id):
        if not self.conn:
             return None
        cur = self.conn.cursor()
        cur.execute("SELECT title, authors, year, pub_url FROM publications WHERE id = ?", (doc_id,))
        row = cur.fetchone()
        return dict(row) if row else None

def main():
    se = SearchEngine()
    print("Welcome to Coventry Vertical Search Engine")
    print("Type 'exit' or 'quit' to stop.")
    
    while True:
        try:
            query = input("\nEnter query: ")
            if query.lower() in ['exit', 'quit']:
                break
                
            results = se.search(query)
            
            print(f"\nTop {len(results)} Results:")
            print("-" * 50)
            if not results:
                print("No matching documents found.")
            
            for i, res in enumerate(results, 1):
                print(f"{i}. {res['title']} ({res['year']})")
                print(f"   Authors: {res['authors']}")
                print(f"   Score: {res['score']:.4f}")
                print(f"   URL: {res['pub_url']}")
                print("-" * 50)
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
