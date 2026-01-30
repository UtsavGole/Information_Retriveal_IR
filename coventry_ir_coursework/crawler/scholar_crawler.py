import os
import json
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

# Import local modules
# Note: When running directly, python path might need adjustment.
# We assume run from root: python -m crawler.scholar_crawler
if __name__ == "__main__":
    import sys
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from crawler.utils import Utils
from crawler.bfs_queue import BFSQueue

class ScholarCrawler:
    def __init__(self, seed_url, max_pages=10, output_dir="crawled_data"):
        self.bfs = BFSQueue()
        self.bfs.add_url(seed_url)
        self.max_pages = max_pages
        self.pages_crawled = 0
        self.output_dir = output_dir
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def crawl(self):
        print("Starting crawl...")
        
        while not self.bfs.is_empty() and self.pages_crawled < self.max_pages:
            url = self.bfs.get_next_url()
            print(f"Processing: {url}")
            
            if not Utils.is_allowed(url):
                print(f"Skipping disallowed URL: {url}")
                continue

            html_content = Utils.fetch_url(url)
            if not html_content:
                continue

            # Parse and Process
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract Data (Publications)
            publications = self.extract_publications(soup)
            if publications:
                self.save_data(url, publications)
            
            # Extract Links (Co-authors, Next page)
            self.extract_links(soup, url)

            self.pages_crawled += 1
            print(f"Crawled {self.pages_crawled}/{self.max_pages}")

        print("Crawl complete.")

    def extract_publications(self, soup):
        """
        Extract publication metadata from a Google Scholar profile page.
        """
        publications = []
        
        # Look for the main table of articles
        # This is heuristics-based and might need adjustment if Scholar changes layout
        # Typical structure: <tr class="gsc_a_tr">...</tr>
        rows = soup.find_all('tr', class_='gsc_a_tr')
        
        for row in rows:
            try:
                title_link = row.find('a', class_='gsc_a_at')
                title = title_link.get_text() if title_link else "Unknown Title"
                pub_url = f"https://scholar.google.com{title_link['href']}" if title_link else ""
                
                authors_div = row.find('div', class_='gs_gray')
                authors = authors_div.get_text() if authors_div else "Unknown Authors"
                
                # Second gs_gray div usually implies venue/year context, but let's grab the explicit year col
                year_span = row.find('span', class_='gsc_a_h gsc_a_hc')
                year = year_span.get_text() if year_span else "0000"
                if not year.isdigit(): 
                    year = "0000"

                publications.append({
                    "title": title,
                    "authors": authors,
                    "year": year,
                    "url": pub_url,
                    "crawled_from": "scholar_profile"
                })
            except Exception as e:
                print(f"Error extracting row: {e}")
                continue
                
        return publications

    def extract_links(self, soup, current_url):
        """
        Finds co-authors or pagination to add to BFS queue.
        """
        # 1. Co-authors
        # Co-authors usually in: <li class="gsc_rsb_aa"> <a href="...">
        co_authors = soup.find_all('li', class_='gsc_rsb_aa')
        for item in co_authors:
            link = item.find('a')
            if link and 'href' in link.attrs:
                full_url = urljoin("https://scholar.google.com", link['href'])
                self.bfs.add_url(full_url)

        # 2. Pagination (Show More) 
        # Button: <button id="gsc_bpf_more">
        # In typical crawling, dealing with JS 'Show More' is hard without Selenium.
        # We will parse standard links if available OR just rely on co-authors for BFS expansion.
        pass

    def save_data(self, url, data):
        """
        Saves extracted data to JSON files.
        """
        filename = Utils.extract_id_from_url(url) + ".json"
        path = os.path.join(self.output_dir, filename)
        
        document = {
            "source_url": url,
            "publications": data,
            "crawled_at": time.time()
        }
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(document, f, indent=4)
        print(f"Saved {len(data)} publications to {filename}")

if __name__ == "__main__":
    # Example Seed (Coventry University specific or generic Scholar profile)
    # Using a known profile URL for testing. 
    # This is a sample placeholder URL.
    SEED = "https://scholar.google.com/citations?user=m8mZJ28AAAAJ&hl=en" 
    crawler = ScholarCrawler(seed_url=SEED, max_pages=5)
    crawler.crawl()
