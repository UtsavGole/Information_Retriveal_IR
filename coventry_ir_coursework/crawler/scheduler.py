import time
import schedule
import os
import subprocess

def run_crawler():
    print("Scheduler: Starting scheduled crawl...")
    # Runs the crawler as a subprocess to ensure clean state
    # Assumes python is in path
    cmd = ["python", "-m", "crawler.scholar_crawler"]
    subprocess.run(cmd, cwd=os.path.join(os.path.dirname(__file__), '..'))
    print("Scheduler: Crawl finished.")

def start_scheduler():
    # Schedule to run every hour (example)
    # For coursework demonstration, we can loop faster or just once
    schedule.every(60).minutes.do(run_crawler)
    
    print("Scheduler started. Press Ctrl+C to exit.")
    
    # Run once immediately for validaton
    run_crawler()

    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print("Scheduler stopped.")

if __name__ == "__main__":
    start_scheduler()
