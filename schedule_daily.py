"""
Scheduler script to run the paper downloader daily
Requires: pip install schedule
"""

import schedule
import time
import logging
from download_papers import HFPapersDownloader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def run_download():
    """Run the paper downloader"""
    logger.info("Starting scheduled paper download...")
    try:
        downloader = HFPapersDownloader()
        downloader.download_daily_papers()
        logger.info("Scheduled download completed successfully")
    except Exception as e:
        logger.error(f"Error during scheduled download: {e}")


def main():
    """Set up daily schedule"""
    schedule.every().day.at("09:00").do(run_download)
    
    logger.info("Scheduler started. Papers will be downloaded daily at 9:00 AM")
    logger.info("Press Ctrl+C to stop")
    
    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")
