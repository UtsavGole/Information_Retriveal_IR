import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from utils import get_db_connection, setup_logger
from preprocessing import TextPreprocessor

logger = setup_logger('indexer', 'indexer.log')

class Indexer:
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.vectorizer = TfidfVectorizer(
            tokenizer=self.preprocessor.tokenize_only, # Build-in tokenizer override
            stop_words=list(self.preprocessor.stop_words), # Pass list of stop words
            ngram_range=(1, 2)
        )
        self.index_file = 'data/index.pkl'

    def build_index(self):
        logger.info("Building index...")
        conn = get_db_connection()
        if not conn:
            return
            
        try:
            # Load data
            df = pd.read_sql("SELECT id, title, abstract FROM publications", conn)
            
            if df.empty:
                logger.warning("No publications found to index.")
                return

            # Combine title and abstract for indexing
            # We treat null abstracts as empty strings
            df['content'] = df['title'] + " " + df['abstract'].fillna('')
            
            # Preprocess content 
            # Note: We can either pre-process text (stemming) here and pass to vectorizer
            # OR use the vectorizer's capabilities.
            # To strictly follow requirements of "Stemming", let's apply our full preprocessor
            logger.info("Preprocessing text...")
            df['processed_content'] = df['content'].apply(lambda x: self.preprocessor.preprocess(x, stem=True))
            
            # Fit and Transform
            logger.info("Fitting TF-IDF...")
            tfidf_matrix = self.vectorizer.fit_transform(df['processed_content'])
            
            # Save everything needed for search
            index_data = {
                'vectorizer': self.vectorizer,
                'tfidf_matrix': tfidf_matrix,
                'doc_ids': df['id'].tolist()
            }
            
            with open(self.index_file, 'wb') as f:
                pickle.dump(index_data, f)
                
            logger.info(f"Index built with {tfidf_matrix.shape[0]} documents and {tfidf_matrix.shape[1]} terms.")
            
        except Exception as e:
            logger.error(f"Indexing failed: {e}")
        finally:
            conn.close()

if __name__ == "__main__":
    indexer = Indexer()
    indexer.build_index()
