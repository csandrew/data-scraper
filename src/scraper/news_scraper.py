from typing import List, Dict, Any
from src.scraper.base import BaseScraper
from src.parsers.html_parser import HTMLParser
from src.utils.logger import setup_logger

class NewsScraper(BaseScraper):
    """Scraper for news websites"""
    
    def __init__(self, source_config: Dict[str, Any] = None):
        super().__init__()
        self.source_config = source_config or {}
        
        # Use provided config or defaults
        self.article_selector = self.source_config.get('article_selector', 
            'article, .story, .news-item, [role="article"]')
        self.title_selector = self.source_config.get('title_selector',
            'h1, h2, h3, .title, .headline')
        self.link_selector = self.source_config.get('link_selector',
            'a')
        self.date_selector = self.source_config.get('date_selector',
            'time, .date, .timestamp')
        
        self.logger.info(f"Configured with selectors: article={self.article_selector[:50]}...")
    
    def parse(self, html: str) -> List[Dict[str, Any]]:
        """Parse news articles from HTML"""
        parser = HTMLParser(html)
        articles = []
        
        # Find all article containers
        article_elements = parser.soup.select(self.article_selector)
        
        if not article_elements:
            self.logger.warning(f"No articles found with selector: {self.article_selector}")
            # Fallback: look for any heading tags
            article_elements = parser.soup.find_all(['h1', 'h2', 'h3'])
        
        self.logger.info(f"Found {len(article_elements)} potential article elements")
        
        for idx, element in enumerate(article_elements[:50]):  # Limit to 50 articles
            try:
                # Extract title
                if element.name in ['h1', 'h2', 'h3']:
                    title = element.get_text(strip=True)
                else:
                    title_elem = element.select_one(self.title_selector)
                    title = title_elem.get_text(strip=True) if title_elem else ''
                
                # Extract link
                link_elem = element.select_one(self.link_selector) if element.name not in ['h1', 'h2', 'h3'] else element.find('a')
                link = ''
                if link_elem:
                    link = link_elem.get('href', '')
                    if link and not link.startswith('http'):
                        # Make relative URLs absolute (assuming BBC domain)
                        link = 'https://www.bbc.com' + link if link.startswith('/') else link
                
                # Extract date
                date_elem = element.select_one(self.date_selector)
                date = date_elem.get_text(strip=True) if date_elem else ''
                if not date and date_elem and date_elem.get('datetime'):
                    date = date_elem.get('datetime')
                
                # Extract summary
                summary_elem = element.select_one('p, .summary, .excerpt, .description')
                summary = summary_elem.get_text(strip=True) if summary_elem else ''
                
                # Only add if we have a meaningful title
                if title and len(title) > 10:
                    articles.append({
                        'title': title[:200],  # Limit title length
                        'link': link[:200] if link else '',
                        'date': date[:50] if date else '',
                        'summary': summary[:300] if summary else '',  # Limit summary length
                        'source_index': idx
                    })
                    
                    if len(articles) >= 30:  # Stop at 30 good articles
                        break
                    
            except Exception as e:
                self.logger.error(f"Error parsing article {idx}: {str(e)}")
                continue
        
        self.logger.info(f"Successfully parsed {len(articles)} articles")
        return articles
    
    def scrape(self, url: str) -> List[Dict[str, Any]]:
        """Complete scraping workflow for news"""
        self.logger.info(f"Starting news scrape from: {url}")
        
        html = self.fetch_page(url)
        if not html:
            self.logger.error("Failed to fetch page content")
            return []
        
        articles = self.parse(html)
        
        # Add metadata to each article
        for article in articles:
            article['source_url'] = url
            article['scrape_timestamp'] = self._get_timestamp()
        
        self.logger.info(f"Scraping complete. Found {len(articles)} articles.")
        return articles
    
    def _get_timestamp(self) -> str:
        """Get current timestamp in ISO format"""
        from datetime import datetime
        return datetime.now().isoformat()