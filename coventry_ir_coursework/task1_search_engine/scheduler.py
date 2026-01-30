import schedule
import time
import subprocess
import logging
from utils import setup_logger

logger = setup_logger('scheduler', 'scheduler.log')

def run_crawler():
    logger.info("Starting weekly crawl...")
    try:
        # Run the crawler as a subprocess
        result = subprocess.run(['python', 'crawler.py'], capture_output=True, text=True)
        if result.returncode == 0:
            logger.info("Crawl completed successfully.")
            logger.info(result.stdout)
        else:
            logger.error(f"Crawl failed with return code {result.returncode}")
            logger.error(result.stderr)
            
        # Optional: Run indexer immediately after
        logger.info("Starting re-indexing...")
        result_idx = subprocess.run(['python', 'indexer.py'], capture_output=True, text=True)
        if result_idx.returncode == 0:
             logger.info("Indexing completed.")
        else:
             logger.error("Indexing failed.")
             
    except Exception as e:
        logger.error(f"An error occurred during scheduled job: {e}")

def main():
    logger.info("Scheduler started. crawler.py will run every Monday at 02:00.")
    
    # Schedule the job
    schedule.every().monday.at("02:00").do(run_crawler)
    
    # Also run once immediately for demonstration if needed, or just wait.
    # For coursework submission, often good to have a flag or just wait.
    # We will just wait loop here.
    
    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == "__main__":
    main()
