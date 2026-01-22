"""
Hugging Face Daily Papers Downloader
Downloads PDFs of papers from https://huggingface.co/papers daily
"""

import os
import re
import json
import requests
from datetime import datetime
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('paper_downloader.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class HFPapersDownloader:
    def __init__(self, base_url="https://huggingface.co/papers", storage_dir="papers"):
        self.base_url = base_url
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        
        self.downloaded_file = self.storage_dir / "downloaded_papers.json"
        self.downloaded_papers = self._load_downloaded_papers()
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def _load_downloaded_papers(self):
        """Load list of already downloaded papers to avoid duplicates"""
        if self.downloaded_file.exists():
            try:
                with open(self.downloaded_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, dict) and 'paper_ids' in data:
                        return set(data['paper_ids'])
                    elif isinstance(data, list):
                        paper_ids = set()
                        for url in data:
                            paper_id = self._extract_paper_id_from_url(url)
                            if paper_id:
                                paper_ids.add(paper_id)
                        return paper_ids
                    else:
                        return set()
            except Exception as e:
                logger.warning(f"Error loading downloaded papers list: {e}")
        return set()
    
    def _save_downloaded_papers(self):
        """Save list of downloaded papers"""
        try:
            with open(self.downloaded_file, 'w', encoding='utf-8') as f:
                json.dump({'paper_ids': list(self.downloaded_papers)}, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving downloaded papers list: {e}")
    
    def _extract_paper_id_from_url(self, url):
        """Extract paper ID (arXiv ID) from URL"""
        match = re.search(r'/papers/(\d{4}\.\d{4,5})', url)
        if match:
            return match.group(1)
        return None
    
    def _get_paper_links(self):
        """Scrape the Hugging Face papers page to get unique paper links"""
        logger.info(f"Fetching papers from {self.base_url}")
        
        try:
            response = self.session.get(self.base_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            paper_ids_seen = set()
            paper_links = []
            
            links = soup.find_all('a', href=True)
            
            for link in links:
                href = link.get('href', '')
                
                paper_id = self._extract_paper_id_from_url(href)
                
                if paper_id:
                    if paper_id in paper_ids_seen:
                        continue
                    
                    if '#' in href:
                        continue
                    
                    if any(nav in href.lower() for nav in ['/trending', '/date/', '/weekly', '/monthly']):
                        continue
                    
                    full_url = urljoin(self.base_url, href)
                    paper_ids_seen.add(paper_id)
                    
                    title = self._get_paper_title(full_url, paper_id)
                    
                    paper_links.append({
                        'title': title,
                        'url': full_url,
                        'paper_id': paper_id
                    })
            
            logger.info(f"Found {len(paper_links)} unique papers")
            return paper_links
            
        except Exception as e:
            logger.error(f"Error fetching papers page: {e}")
            return []
    
    def _get_paper_title(self, paper_url, paper_id):
        """Get paper title from individual paper page"""
        try:
            response = self.session.get(paper_url, timeout=30)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                title_elem = soup.find('h1') or soup.find('h2') or soup.find('title')
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    title = re.sub(r'\s*[-|]\s*Hugging Face.*$', '', title, flags=re.I)
                    title = re.sub(r'^Hugging Face\s*[-|]\s*', '', title, flags=re.I)
                    if title and len(title) > 5:
                        return title
                
                meta_title = soup.find('meta', property='og:title')
                if meta_title and meta_title.get('content'):
                    return meta_title.get('content').strip()
                
        except Exception as e:
            logger.debug(f"Error fetching paper title from {paper_url}: {e}")
        
        return f"Paper {paper_id}"
    
    def _extract_title_from_link(self, link):
        """Extract paper title from link element"""
        title = link.get('title') or link.get('aria-label')
        if not title:
            parent = link.parent
            if parent:
                title_elem = parent.find(['h1', 'h2', 'h3', 'h4', 'span', 'div'], 
                                        class_=re.compile(r'title|name', re.I))
                if title_elem:
                    title = title_elem.get_text(strip=True)
        return title or "Unknown Paper"
    
    def _extract_title_from_container(self, container):
        """Extract paper title from container element"""
        title_elem = container.find(['h1', 'h2', 'h3', 'h4', 'span', 'div'], 
                                   class_=re.compile(r'title|name', re.I))
        if title_elem:
            return title_elem.get_text(strip=True)
        return "Unknown Paper"
    
    def _sanitize_filename(self, filename):
        """Sanitize filename for filesystem"""
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        if len(filename) > 200:
            filename = filename[:200]
        return filename.strip()
    
    def _convert_arxiv_to_pdf(self, url):
        """Convert arXiv abstract URL to PDF URL"""
        if 'arxiv.org/abs/' in url:
            return url.replace('/abs/', '/pdf/') + '.pdf'
        elif 'arxiv.org/pdf/' in url:
            if not url.endswith('.pdf'):
                return url + '.pdf'
            return url
        elif 'arxiv.org/e-print/' in url:
            return url.replace('/e-print/', '/pdf/') + '.pdf'
        return None
    
    def _find_pdf_url(self, url):
        """Try to find PDF URL from a given URL"""
        if url.lower().endswith('.pdf') or 'arxiv.org/pdf' in url:
            return url
        
        if 'arxiv.org/abs/' in url:
            pdf_url = self._convert_arxiv_to_pdf(url)
            if pdf_url:
                return pdf_url
        
        try:
            response = self.session.get(url, allow_redirects=True, timeout=30)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                pdf_links = soup.find_all('a', href=re.compile(r'\.pdf$|arxiv\.org/pdf', re.I))
                if pdf_links:
                    pdf_url = urljoin(url, pdf_links[0].get('href'))
                    return pdf_url
                
                arxiv_links = soup.find_all('a', href=re.compile(r'arxiv\.org/abs/', re.I))
                if arxiv_links:
                    arxiv_url = urljoin(url, arxiv_links[0].get('href'))
                    return self._convert_arxiv_to_pdf(arxiv_url)
                
                content_type = response.headers.get('Content-Type', '').lower()
                if 'pdf' in content_type:
                    return url
        except Exception as e:
            logger.debug(f"Error finding PDF URL: {e}")
        
        return None
    
    def _download_pdf(self, url, title, paper_id, date_str):
        """Download a PDF from URL"""
        if paper_id in self.downloaded_papers:
            logger.info(f"Already downloaded: {title} (ID: {paper_id})")
            return False
        
        try:
            logger.info(f"Processing: {title}")
            logger.info(f"URL: {url}")
            
            pdf_url = self._find_pdf_url(url)
            
            if not pdf_url:
                logger.warning(f"Could not find PDF URL for: {title}")
                return False
            
            logger.info(f"Downloading PDF from: {pdf_url}")
            
            response = self.session.get(pdf_url, allow_redirects=True, timeout=30, stream=True)
            response.raise_for_status()
            
            content_type = response.headers.get('Content-Type', '').lower()
            is_pdf = 'pdf' in content_type or pdf_url.lower().endswith('.pdf')
            
            if not is_pdf:
                first_chunk = b''
                for chunk in response.iter_content(chunk_size=4):
                    first_chunk = chunk
                    break
                
                if not first_chunk.startswith(b'%PDF'):
                    logger.warning(f"URL does not appear to be a PDF: {pdf_url}")
                    return False
                
                response = self.session.get(pdf_url, allow_redirects=True, timeout=30, stream=True)
                response.raise_for_status()
            
            safe_title = self._sanitize_filename(title)
            filename = f"{safe_title}.pdf"
            filepath = self.storage_dir / date_str / filename
            
            counter = 1
            original_filepath = filepath
            while filepath.exists():
                filename = f"{safe_title}_{counter}.pdf"
                filepath = self.storage_dir / date_str / filename
                counter += 1
            
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            if filepath.exists() and filepath.stat().st_size > 0:
                with open(filepath, 'rb') as f:
                    if not f.read(4).startswith(b'%PDF'):
                        logger.warning(f"Downloaded file is not a valid PDF: {filename}")
                        filepath.unlink()
                        return False
                
                logger.info(f"Successfully downloaded: {filename} ({filepath.stat().st_size} bytes)")
                self.downloaded_papers.add(paper_id)
                return True
            else:
                logger.error(f"Download failed or file is empty: {filename}")
                if filepath.exists():
                    filepath.unlink()
                return False
                
        except Exception as e:
            logger.error(f"Error downloading {title}: {e}")
            return False
    
    def download_daily_papers(self):
        """Main method to download all papers from the daily page"""
        date_str = datetime.now().strftime("%Y-%m-%d")
        logger.info(f"Starting daily paper download for {date_str}")
        
        date_dir = self.storage_dir / date_str
        date_dir.mkdir(parents=True, exist_ok=True)
        
        paper_links = self._get_paper_links()
        
        if not paper_links:
            logger.warning("No paper links found. The page structure may have changed.")
            return
        
        downloaded_count = 0
        failed_count = 0
        
        for paper in paper_links:
            success = self._download_pdf(paper['url'], paper['title'], paper['paper_id'], date_str)
            if success:
                downloaded_count += 1
            else:
                failed_count += 1
            
            time.sleep(1)
        
        self._save_downloaded_papers()
        
        logger.info(f"Download complete. Downloaded: {downloaded_count}, Failed: {failed_count}")
        
        summary = {
            'date': date_str,
            'total_found': len(paper_links),
            'downloaded': downloaded_count,
            'failed': failed_count,
            'papers': [
                {
                    'title': p['title'],
                    'url': p['url'],
                    'paper_id': p['paper_id'],
                    'downloaded': p['paper_id'] in self.downloaded_papers
                }
                for p in paper_links
            ]
        }
        
        summary_file = date_dir / "summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Summary saved to {summary_file}")


def main():
    """Main entry point"""
    downloader = HFPapersDownloader()
    downloader.download_daily_papers()


if __name__ == "__main__":
    main()
