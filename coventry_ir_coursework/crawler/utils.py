import requests
import time
from urllib.parse import urlparse
import random

# Global configuration
USER_AGENT = "CoventryCourseworkCrawler/1.0 (+http://coventry.ac.uk)"
CRAWL_DELAY = 1  # Seconds between requests to polite servers

class Utils:
    
    @staticmethod
    def is_allowed(url):
        """
        Simple check if a URL is allowed. 
        In a real scenario, we would parse robots.txt.
        For this coursework, we assume standard politeness is sufficient
        if we verify we aren't hitting sensitive endpoints.
        """
        parsed = urlparse(url)
        # Avoid common disallow paths for google scholar just in case
        if "scholar.google" in parsed.netloc:
            if "/citations?" not in parsed.path and "/scholar?" not in parsed.path:
                 # Allow only specific profile or search paths roughly
                 pass
            # Google Scholar is extremely strict; we might get 429s. 
            # We proceed with caution.
        return True

    @staticmethod
    def fetch_url(url):
        """
        Fetches a URL with a proper User-Agent and delay.
        """
        time.sleep(CRAWL_DELAY + random.uniform(0, 1)) # Add jitter
        
        headers = {
            "User-Agent": USER_AGENT
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                return response.text
            else:
                print(f"Failed to fetch {url}: Status {response.status_code}")
                return None
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None

    @staticmethod
    def extract_id_from_url(url):
        """
        Extracts a unique ID from a url to use as a filename or key.
        """
        import hashlib
        return hashlib.md5(url.encode('utf-8')).hexdigest()
