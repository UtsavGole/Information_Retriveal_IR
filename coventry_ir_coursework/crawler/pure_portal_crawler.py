import os
import json
import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# Import local modules
if __name__ == "__main__":
    import sys
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from crawler.utils import Utils
from crawler.bfs_queue import BFSQueue

class PurePortalCrawler:
    def __init__(self, seed_url, max_pages=20, output_dir="crawled_data"):
        self.bfs = BFSQueue()
        self.bfs.add_url(seed_url)
        self.max_pages = max_pages
        self.pages_crawled = 0
        self.output_dir = output_dir
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

        # Setup Selenium WebDriver
        self.driver = self._setup_driver()

    def _setup_driver(self):
        print("Setting up Selenium WebDriver...")
        chrome_options = Options()
        # chrome_options.add_argument("--headless")  # DISABLED HEADLESS FOR DEBUGGING
        chrome_options.add_argument("--start-maximized") # Open maximized
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36")
        
        try:
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)
            return driver
        except Exception as e:
            print(f"Failed to initialize WebDriver: {e}")
            print("Ensure Google Chrome is installed on the system.")
            return None

    def crawl(self):
        if not self.driver:
            print("Driver not initialized. Aborting.")
            return

        print(f"Starting crawl from {self.bfs.queue[0]}...")
        
        # Initial navigation to allow manual CAPTCHA solving
        print("Initial navigation to Seed URL...")
        try:
            self.driver.get(self.bfs.queue[0])
            print("\n" + "="*50)
            print("Action Required: Please solve the Cloudflare CAPTCHA in the browser window.")
            print("Once the page loads the list of people, return here.")
            input("Press Enter to continue the crawler...")
            print("="*50 + "\n")
        except Exception as e:
            print(f"Initial navigation failed: {e}")

        while not self.bfs.is_empty() and self.pages_crawled < self.max_pages:
            url = self.bfs.get_next_url()
            print(f"Processing: {url}")
            
            if "pureportal.coventry.ac.uk" not in url:
                continue

            try:
                self.driver.get(url)
                # Wait longer for JS to load (Pure Portal can be slow)
                time.sleep(8) 
                
                # Scroll to bottom
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(3) 
                
                html_content = self.driver.page_source
                soup = BeautifulSoup(html_content, 'html.parser')
                
                print(f"DEBUG: Page Title: {self.driver.title}")
                print(f"DEBUG: HTML Content Length: {len(html_content)}")

                # Determine Page Type and Process
                # Determine Page Type and Process
                # We want to extract publications from Persons AND Organisations
                if "/persons/" in url or "/organisations/" in url:
                    self.process_page(soup, url)
                
                self.extract_links(soup, url)

                self.pages_crawled += 1
                print(f"Crawled {self.pages_crawled}/{self.max_pages}")

            except Exception as e:
                print(f"Error crawling {url}: {e}")

        print("Pure Portal Crawl complete.")
        input("Press Enter to close the browser...")
        self.driver.quit()

    def process_page(self, soup, url):
        publications = self.extract_publications(soup)
        if publications:
            self.save_data(url, publications)

    def extract_publications(self, soup):
        publications = []
        
        # Pure Portal: Look for research output list items
        # Try multiple common selectors
        results = soup.find_all('div', class_='result-container')
        if not results:
            results = soup.find_all('li', class_='list-result-item')

        for item in results:
            try:
                # Title
                title_elem = item.find('h3', class_='title')
                if not title_elem: continue
                
                title_link = title_elem.find('a')
                title = title_link.get_text(strip=True) if title_link else title_elem.get_text(strip=True)
                pub_url = urljoin("https://pureportal.coventry.ac.uk", title_link['href']) if title_link else ""
                
                # Authors
                # Try multiple selectors common in Pure Portal
                authors = "Unknown Authors"
                author_selectors = [
                    ('div', 'persons'),
                    ('p', 'persons'),
                    ('span', 'persons'),
                    ('div', 'rendering_person'),
                    ('span', 'author'),
                    ('a', 'person')  # Added based on debug HTML
                ]
                
                for tag, class_name in author_selectors:
                    authors_elem = item.find(tag, class_=class_name)
                    if authors_elem:
                        authors = authors_elem.get_text(strip=True)
                        break
                
                # Year
                date_elem = item.find('span', class_='date')
                year = "0000"
                if date_elem:
                    import re
                    match = re.search(r'\d{4}', date_elem.get_text(strip=True))
                    if match: year = match.group(0)

                publications.append({
                    "title": title,
                    "authors": authors,
                    "year": year,
                    "url": pub_url,
                    "crawled_from": "pure_portal_selenium"
                })
            except Exception as e:
                continue
                
        return publications

    def extract_links(self, soup, current_url):
        # Debug: Print total links found on page
        all_links = soup.find_all('a', href=True)
        print(f"DEBUG: Found {len(all_links)} total links on page.")

        count_added = 0
        for link in all_links:
            href = link['href']
            # Pure Portal: Person links (/en/persons/) OR Organisation links (/en/organisations/)
            if "/en/persons/" in href or "/en/organisations/" in href:
                full_url = urljoin("https://pureportal.coventry.ac.uk", href)
                
                # Filter out the directory root itself and filters
                if full_url == "https://pureportal.coventry.ac.uk/en/persons/" or "?" in full_url:
                    continue
                    
                added = self.bfs.add_url(full_url)
                if added: count_added += 1

        print(f"DEBUG: Added {count_added} new unique URLs to queue.")
                    
        # Pagination
        # Pure Portal often uses: <li class="next"><a href="...">
        next_page = soup.select_one('li.next a')
        if not next_page:
             next_page = soup.find('a', class_='next')
        if not next_page:
             # Try finding by text "Next" or symbol
             next_page = soup.find('a', string=lambda t: t and ("Next" in t or "next" in t.lower() or ">" in t))

        if next_page:
            next_url = urljoin("https://pureportal.coventry.ac.uk", next_page['href'])
            self.bfs.add_url(next_url)
            print(f"DEBUG: Found Next Page link: {next_url}")

    def save_data(self, url, data):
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
    print("=========================================")
    print("   STARTING SELENIUM PURE PORTAL CRAWLER")
    print("   (This uses Google Chrome to bypass 403)")
    print("=========================================")
    # Updated Seed URL to ICS Research Centre
    SEED = "https://pureportal.coventry.ac.uk/en/organisations/ics-research-centre-for-computational-science-and-mathematical-mo/" 
    # Increased to 50 to ensure we cover enough directory pages (BFS traverses profiles too)
    crawler = PurePortalCrawler(seed_url=SEED, max_pages=50)
    crawler.crawl()
