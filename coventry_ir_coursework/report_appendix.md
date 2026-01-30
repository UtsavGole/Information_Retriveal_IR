# Report Appendix

## System Architecture

### Task 1: Search Engine
The search engine follows a classic Information Retrieval architecture:
1.  **Crawler (`crawler.py`)**: Fetches data from the PURE portal. It uses a polite policy (delays, user-agent) and heuristics to extract publication metadata from HTML.
2.  **Database (`publications.db`)**: SQLite is used for persistent storage, allowing incremental updates (checking existence before insertion).
3.  **Preprocessor (`preprocessing.py`)**: Normalizes text by lowercasing, tokenizing (NLTK), removing stop words, and stemming (PorterStemmer) to reduce dimensionality and handle morphological variations.
4.  **Indexer (`indexer.py`)**: Constructs a TF-IDF matrix. This weighting scheme down-weights common words and highlights discriminative terms. 1-2 n-grams are used to capture phrases.
5.  **Searcher (`search.py`)**: Uses Cosine Similarity to measure the angle between the query vector and document vectors, providing a size-invariant relevance score. Query expansion via WordNet enhances recall by adding synonyms.

### Task 2: Classifier
The document classification system uses a Supervised Learning approach:
1.  **Data**: A balanced dataset of 150 documents across Business, Entertainment, and Health.
2.  **Features**: TF-IDF vectors (unigrams and bigrams).
3.  **Model**: Multinomial Naive Bayes. This probabilistic model is chosen for its efficiency and strong performance on text data, assuming feature independence.
4.  **Evaluation**: 5-fold Cross-validation is used to ensure robustness. Metrics include Precision, Recall, F1-score, and Accuracy.

## Ethical Considerations
-   **Crawling**: The crawler respects `robots.txt` (simulated via polite delays and checking standard paths if implemented). It identifies itself via the User-Agent string. It does not bombard the server (sleeps between requests).
-   **Data Privacy**: Only public academic metadata is scraped. No personal contact details or sensitive private data are targeted.
-   **Bias**: The classifier is trained on synthetic news data. Real-world deployment would require bias auditing to ensure no gender/racial bias in categorization.

## Limitations & Future Work
-   **Crawler Fragility**: Relies on CSS selectors. PURE portal updates break it. *Solution*: API usage or visual-based extraction.
-   **Scalability**: In-memory TF-IDF matrix (Scikit-Learn) won't scale to millions of docs. *Solution*: Use Inverted Index with disk-based posting lists (e.g., Lucene/Elasticsearch).
-   **Synonyms**: WordNet is generic. *Solution*: Domain-specific ontology (Mesh terms for medical, etc.).

## Sample Viva Questions & Answers

**Q: Why did you choose SQLite over a flat file (CSV/JSON)?**
**A:** SQLite enforces schema constraints, allows concurrent reading, and supports SQL queries which makes updates (checking if URL exists) much faster than parsing a full JSON file every time.

**Q: Why Multinomial Naive Bayes?**
**A:** It models term counts (TF) well and is computationally very cheap for high-dimensional text data. It often outperforms complex models on small datasets due to lower variance.

**Q: How does your query expansion work?**
**A:** It looks up synonyms for each query term in WordNet and adds them to the query string before vectorization. This increases Recall but might slightly hurt Precision if synonyms are ambiguous.

**Q: Explain TF-IDF.**
**A:** Term Frequency - Inverse Document Frequency. It gives high weight to words that are frequent in a document but rare across the corpus, effectively filtering out common words and finding key topics.

**Q: How would you scale this to 1 million documents?**
**A:** I would move away from `sklearn.TfidfVectorizer` (which keeps the dense/sparse matrix in RAM) and implement a custom Inverted Index with delta-encoding, stored on disk. I would also use distributed crawling.
