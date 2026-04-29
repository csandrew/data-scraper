from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional, Callable
from src.utils.logger import setup_logger

class HTMLParser:
    """Utility class for HTML parsing operations"""
    
    def __init__(self, html: str, parser: str = 'html5lib'):  
        self.soup = BeautifulSoup(html, parser)
        self.logger = setup_logger('HTMLParser')
    
    @classmethod
    def from_url(cls, url: str, fetcher=None):
        """Alternative constructor that fetches URL first"""
        pass
    
    def find_by_selector(self, selector: str, attribute: Optional[str] = None) -> List[str]:
        """Find elements by CSS selector and extract text or attribute"""
        elements = self.soup.select(selector)
        
        results = []
        for elem in elements:
            if attribute:
                value = elem.get(attribute, '').strip()
            else:
                value = elem.get_text(strip=True)
            
            if value:
                results.append(value)
        
        return results
    
    def find_by_tag(self, tag: str, class_name: Optional[str] = None, **attrs) -> List[str]:
        """Find elements by tag name and optional class"""
        if class_name:
            elements = self.soup.find_all(tag, class_=class_name, **attrs)
        else:
            elements = self.soup.find_all(tag, **attrs)
        
        return [elem.get_text(strip=True) for elem in elements if elem.get_text(strip=True)]
    
    def extract_structured_data(self, mapping: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract structured data based on mapping configuration
        
        mapping format:
        {
            'title': {'selector': 'h1.article-title', 'type': 'text'},
            'link': {'selector': 'a.article-link', 'type': 'attribute', 'attr': 'href'},
            'price': {'selector': 'span.price', 'type': 'text', 'clean': 'currency'}
        }
        """
        results = []
        
        # Get the base container (assuming all data is in similar containers)
        containers = self.soup.select('body')  # This needs to be customized per use case
        
        # This is a simplified version - will be enhanced in concrete scrapers
        return results
    
    def safe_extract(self, element, selector: str, default: str = '') -> str:
        """Safely extract text from an element using CSS selector"""
        found = element.select_one(selector)
        return found.get_text(strip=True) if found else default