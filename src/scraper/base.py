from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import time
import random
import requests
from tenacity import retry, stop_after_attempt, wait_exponential
from src.utils.logger import setup_logger
from config.settings import ScraperConfig

class BaseScraper(ABC):
    """Abstract base class for all scrapers"""
    
    def __init__(self, config: Optional[ScraperConfig] = None):
        self.config = config or ScraperConfig()
        self.logger = setup_logger(self.__class__.__name__)
        self.session = self._create_session()
    
    def _create_session(self) -> requests.Session:
        """Create and configure a requests session"""
        session = requests.Session()
        session.headers.update(self.config.get_random_headers())
        return session
    
    def _rate_limit(self):
        """Apply rate limiting with random jitter"""
        delay = self.config.REQUEST_DELAY + random.uniform(0, self.config.REQUEST_JITTER)
        time.sleep(delay)
    
    @retry(
        stop=stop_after_attempt(ScraperConfig.MAX_RETRIES),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def fetch_page(self, url: str) -> Optional[str]:
        """Fetch webpage content with retry logic"""
        
        self.logger.info(f"Fetching: {url}")
        self._rate_limit()
        
        try:
            response = self.session.get(
                url, 
                timeout=self.config.DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            self.logger.info(f"Successfully fetched: {url} (Status: {response.status_code})")
            return response.text
            
        except requests.RequestException as e:
            self.logger.error(f"Failed to fetch {url}: {str(e)}")
            raise
    
    @abstractmethod
    def parse(self, html: str) -> List[Dict[str, Any]]:
        """Parse HTML and extract structured data - must be implemented"""
        pass
    
    @abstractmethod
    def scrape(self, url: str) -> List[Dict[str, Any]]:
        """Complete scraping workflow - must be implemented"""
        pass
    
    def close(self):
        """Clean up resources"""
        if self.session:
            self.session.close()
            self.logger.info("Session closed")