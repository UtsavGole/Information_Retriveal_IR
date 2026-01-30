import numpy as np

def precision_at_k(relevant_docs, retrieved_docs, k):
    """
    Computes Precision@K.
    relevant_docs: set of relevant doc IDs (or URLs)
    retrieved_docs: list of retrieved doc IDs (or URLs) ordered by rank
    k: cutoff
    """
    retrieved_k = retrieved_docs[:k]
    if not retrieved_k:
        return 0.0
    
    relevant_count = 0
    for doc in retrieved_k:
        if doc in relevant_docs:
            relevant_count += 1
            
    return relevant_count / k

def recall_at_k(relevant_docs, retrieved_docs, k):
    """
    Computes Recall@K.
    """
    if not relevant_docs:
        return 0.0
        
    retrieved_k = retrieved_docs[:k]
    relevant_count = 0
    for doc in retrieved_k:
        if doc in relevant_docs:
            relevant_count += 1
            
    return relevant_count / len(relevant_docs)

def calculate_mrr(relevant_docs, retrieved_docs):
    """
    Computes Mean Reciprocal Rank (MRR) for a single query.
    Note: Usually MRR is averaged over multiple queries. This function returns RR.
    """
    for i, doc in enumerate(retrieved_docs):
        if doc in relevant_docs:
            return 1.0 / (i + 1)
    return 0.0

def evaluate_system(ground_truth, search_engine_instance):
    """
    Runs evaluation over a set of queries.
    ground_truth: dict { query: {relevant_doc_ids} }
    search_engine_instance: object with a search(query) method returning list of doc_ids
    """
    precisions_k = [] # Using K=10 widely
    recalls_k = []
    rrs = []
    
    K = 10
    
    print(f"Starting Evaluation on {len(ground_truth)} queries (K={K})...")
    
    for query, relevant_set in ground_truth.items():
        results = search_engine_instance.search(query, top_k=50) # Get more to verify recall
        # Extract IDs/URLs from results
        # Assuming results is list of dicts with 'pub_url' or similar
        retrieved_ids = [r['pub_url'] for r in results]
        
        p_k = precision_at_k(relevant_set, retrieved_ids, K)
        r_k = recall_at_k(relevant_set, retrieved_ids, K)
        rr = calculate_mrr(relevant_set, retrieved_ids)
        
        precisions_k.append(p_k)
        recalls_k.append(r_k)
        rrs.append(rr)
        
        print(f"Query: '{query}' | P@{K}: {p_k:.2f} | R@{K}: {r_k:.2f} | RR: {rr:.2f}")
        
    mean_p = np.mean(precisions_k)
    mean_r = np.mean(recalls_k)
    mrr = np.mean(rrs)
    
    print("-" * 40)
    print(f"Mean P@{K}: {mean_p:.4f}")
    print(f"Mean R@{K}: {mean_r:.4f}")
    print(f"MRR:       {mrr:.4f}")
    print("-" * 40)
    
    return mean_p, mean_r, mrr
