import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from search.ranker import Ranker
from index.inverted_index import InvertedIndex

class QueryProcessor:
    def __init__(self, index_file="index/index.pkl"):
        self.ranker = Ranker(index_file)
        self.indexer = self.ranker.indexer # Access the underlying indexer for preprocessing

    def process(self, query):
        """
        Full pipeline: Preprocess -> Rank -> Format
        """
        # 1. Preprocess
        tokens = self.indexer.preprocess(query)
        
        if not tokens:
            return []

        # 2. Rank
        results = self.ranker.rank_documents(tokens)
        
        return results

    def group_results(self, results, by='year'):
        """
        Groups results by a key (year or authors).
        """
        grouped = {}
        for r in results:
            key = r.get(by, "Unknown")
            if key not in grouped:
                grouped[key] = []
            grouped[key].append(r)
        return grouped

if __name__ == "__main__":
    qp = QueryProcessor()
    # print(qp.process("machine learning"))
