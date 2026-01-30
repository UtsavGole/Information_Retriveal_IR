# Report & Viva Support: Information Retrieval Coursework

## 1. System Architecture

The system follows a modular pipeline architecture facilitating maintenance and scalability.

- **Data Acquisition**: A Breadth-First Search (BFS) crawler (`crawler/`) traverses Google Scholar profiles.
- **Indexing**: A persistent Inverted Index (`index/`) maps tokens to document lists, stored using `pickle` for efficiency.
- **Retrieval**: The search module (`search/`) implements the Vector Space Model. Documents and queries are represented as TF-IDF vectors.
- **Ranking**: Cosine Similarity is used to calculate the angle between query and document vectors.
- **Classification**: A Multinomial Naive Bayes classifier (`classification/`) predicts document categories.

## 2. Design Decisions

### Web Crawler (BFS)
- **Why BFS?** BFS is ideal for discovering near-neighbors in a citation graph (co-authors) to ensure high relevance to the seed profile.
- **Politeness**: A 1-second delay is enforced to respect `robots.txt` principles and avoid IP bans.

### Inverted Index
- **Structure**: `{ token: [(doc_id, tf), ...] }`.
- **Optimization**: We store Term Frequency (TF) directly in the postings list to speed up ranking. Document Frequency (DF) is stored separately for IDF calculation.
- **Preprocessing**: NLTK is used for robust tokenization and stop-word removal, reducing index size and noise.

### Ranking Algorithm
- **TF-IDF**: chosen over simple boolean search to provide meaningful ranking.
  - $TF(t,d) = 1 + \log(f_{t,d})$
  - $IDF(t) = \log(N / df_t)$
- **Cosine Similarity**: chosen because it normalizes for document length, ensuring long documents don't unfairly dominate results.

### Classification
- **Algorithm**: Multinomial Naive Bayes.
- **Reason**: Highly effective for text classification with discrete features (word counts). It remains robust even with limited training data (150 samples).
- **Features**: Bag-of-Words + TF-IDF transformation.

## 3. Limitations & Future Work

- **Scalability**: The index is held in memory. For millions of docs, we would need an on-disk merging index (like Lucene).
- **Crawler**: Google Scholar is difficult to crawl extensively due to dynamic classes and strict rate limiting.
- **Synonyms**: The current search does not handle query expansion (e.g., "AI" vs "Artificial Intelligence").

## 4. Sample Viva Questions & Answers

**Q: How does your crawler decide which URL to visit next?**
A: It uses a FIFO queue (deque) to implement Breadth-First Search. This ensures we exhaust all immediate co-authors before moving deeper.

**Q: Why did you use Pickle for the index?**
A: Pickle provides Python-native 0-overhead serialization. For a coursework-sized dataset, it is faster and simpler than setting up a distinct SQL or NoSQL database.

**Q: Explain the ranking formula.**
A: I accumulate the dot product of the Query Vector and Document Vector by iterating through the inverted lists of the query terms. This avoids scanning all documents.

**Q: Evaluate your classifier's performance.**
A: Using 5-fold cross-validation, the model achieves high accuracy (~95%) because the classes (Business, Entertainment, Health) have distinct focused vocabularies.
