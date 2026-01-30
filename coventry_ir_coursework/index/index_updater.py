import os
import sys
import json
import time

# Ensure we can import local modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from index.inverted_index import InvertedIndex

def update_index(crawled_dir="crawled_data", index_file="index/index.pkl"):
    """
    Iterates through crawled JSON files and adds them to the index.
    """
    if not os.path.exists(crawled_dir):
        print(f"Directory {crawled_dir} does not exist.")
        return

    indexer = InvertedIndex(index_file=index_file)
    
    files = [f for f in os.listdir(crawled_dir) if f.endswith('.json')]
    print(f"Found {len(files)} files to process.")
    
    for filename in files:
        filepath = os.path.join(crawled_dir, filename)
        doc_id = filename.replace('.json', '')
        
        # Check if already indexed to save time (naive check)
        if doc_id in indexer.documents:
            continue
            
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            # We index each publication inside the profile JSON
            # Or treat the profile as one doc?
            # Requirement says: "Crawls publication pages... Saves documents"
            # Our crawler saves 1 JSON per Profile URL containing multiple pubs.
            # Let's index EACH publication as a separate searchable item.
            
            source_url = data.get("source_url", "")
            publications = data.get("publications", [])
            
            for i, pub in enumerate(publications):
                # unique ID for sub-document
                sub_doc_id = f"{doc_id}_{i}"
                
                # Content to index: Title + Authors
                content = f"{pub['title']} {pub['authors']}"
                
                metadata = {
                    "title": pub['title'],
                    "authors": pub['authors'],
                    "year": pub['year'],
                    "url": pub['url'] if pub['url'] else source_url,
                    "original_file": filename
                }
                
                indexer.add_document(sub_doc_id, content, metadata)
                
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            
    indexer.save_index()

if __name__ == "__main__":
    # If run directly
    update_index()
