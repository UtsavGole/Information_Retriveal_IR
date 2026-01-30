import requests
from bs4 import BeautifulSoup
import time
import random
import logging
from urllib.parse import urljoin
from utils import setup_logger, get_db_connection, init_db

logger = setup_logger('crawler', 'crawler.log')

# Target configuration
BASE_URL = "https://pureportal.coventry.ac.uk/en/organisations/ics-research-centre-for-computational-science-and-mathematical-mo/publications/"
USER_AGENT = "CoventryCourseworkCrawler/1.0 (+http://coventry.ac.uk/student-project)"

class PurePortalCrawler:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': USER_AGENT})
        self.conn = get_db_connection()
        if self.conn:
            init_db(self.conn)
        else:
            logger.error("Failed to connect to database.")
            exit(1)
            
    def crawl(self, max_pages=5):
        """
        Crawls the publications pages.
        max_pages: safety limit for the coursework to avoid infinite loops
        """
        current_url = BASE_URL
        pages_crawled = 0
        
        while current_url and pages_crawled < max_pages:
            logger.info(f"Crawling page {pages_crawled + 1}: {current_url}")
            
            try:
                response = self.session.get(current_url)
                if response.status_code != 200:
                    logger.error(f"Failed to fetch {current_url}: {response.status_code}")
                    break
                    
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # PURE Portal typically uses 'result-container' or 'list-result-item'
                # Inspecting standard PURE: ul.list-results > li.list-result-item
                results = soup.select('li.portal_list_item') 
                if not results:
                     results = soup.select('.result-container') # Fallback
                
                logger.info(f"Found {len(results)} publications on this page.")
                
                for item in results:
                    self.process_item(item)
                    
                # Pagination
                # Usually a 'next' link
                next_link = soup.select_one('a.next')
                if next_link and 'href' in next_link.attrs:
                    current_url = urljoin(BASE_URL, next_link['href'])
                    pages_crawled += 1
                    time.sleep(random.uniform(1, 3)) # Polite delay
                else:
                    logger.info("No next page found. Crawling finished.")
                    current_url = None
                    
            except Exception as e:
                logger.error(f"Error crawling {current_url}: {e}")
                break
                
        self.conn.close()
        logger.info("Crawl session finished.")
        
    def process_item(self, item):
        try:
            # Title & Link
            # Standard: h3.title > a
            title_elem = item.select_one('h3.title a') or item.select_one('.title a')
            if not title_elem:
                return # Skip valid items
                
            title = title_elem.get_text(strip=True)
            pub_url = title_elem['href']
            
            # Authors
            # Standard: p.persons > a or span
            # Or: div.rendering_person_list
            authors_elems = item.select('.persons a') or item.select('.authors span')
            authors = ", ".join([a.get_text(strip=True) for a in authors_elems])
            
            # Author Profile URL (First one)
            author_profile_url = authors_elems[0]['href'] if authors_elems and authors_elems[0].name == 'a' and 'href' in authors_elems[0].attrs else None
            
            # Year
            # Standard: span.date
            date_elem = item.select_one('.date')
            year = date_elem.get_text(strip=True)[-4:] if date_elem else "Unknown" # Simple heuristic
            
            # Abstract - Usually not on list page, need to visit details?
            # Coursework req: "Extract... Abstract (if available)"
            # Doing a sub-request for each item is slow but standard for "vertical search engines".
            # For coursework, let's fetch it if we want high marks.
            abstract = self.fetch_abstract(pub_url)
            
            self.save_publication(title, authors, year, abstract, pub_url, author_profile_url)
            
        except Exception as e:
            logger.error(f"Error processing item: {e}")

    def fetch_abstract(self, url):
        try:
            time.sleep(random.uniform(0.5, 1.0)) # Polite
            resp = self.session.get(url)
            if resp.status_code == 200:
                s = BeautifulSoup(resp.content, 'html.parser')
                # Abstract usually in div.textblock
                abstract_div = s.select_one('.textblock') or s.select_one('.abstract-text')
                if abstract_div:
                    return abstract_div.get_text(strip=True)
        except:
            pass
        return ""

    def save_publication(self, title, authors, year, abstract, pub_url, author_profile_url):
        try:
            cur = self.conn.cursor()
            cur.execute("""
                INSERT OR IGNORE INTO publications 
                (title, authors, year, abstract, pub_url, author_profile_url)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (title, authors, year, abstract, pub_url, author_profile_url))
            self.conn.commit()
        except Exception as e:
            logger.error(f"DB Error: {e}")

if __name__ == "__main__":
    crawler = PurePortalCrawler()
    crawler.crawl()
