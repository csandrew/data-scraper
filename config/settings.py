import random
from fake_useragent import UserAgent

class ScraperConfig:
    """Central configuration for scraper settings"""
    
    # Request settings
    DEFAULT_TIMEOUT = 10
    MAX_RETRIES = 3
    RETRY_DELAY = 1  # seconds
    
    # Headers
    ua = UserAgent()
    DEFAULT_HEADERS = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
    }
    
    @classmethod
    def get_random_headers(cls):
        """Get headers with a random user agent to avoid blocking"""
        headers = cls.DEFAULT_HEADERS.copy()
        headers['User-Agent'] = cls.ua.random
        return headers
    
    # Rate limiting
    REQUEST_DELAY = 1  # seconds between requests
    REQUEST_JITTER = 0.5  # random jitter to appear more human
    
    # Output settings
    CSV_ENCODING = 'utf-8-sig'  # Excel-compatible UTF-8
    OUTPUT_DIR = 'output'