# config/websites.py
# Configuration for different news websites

WEBSITE_CONFIGS = {
    'bbc': {
        'url': 'https://www.bbc.com/news',
        'article_selector': 'article, [data-testid="card"]',
        'title_selector': 'h2, [data-testid="card-headline"]',
        'link_selector': 'a[href*="/news/"]',
        'date_selector': 'time, [data-testid="card-timestamp"]'
    },
    'cnn': {
        'url': 'https://edition.cnn.com',
        'article_selector': '.container__item, article',
        'title_selector': '.container__headline, h3',
        'link_selector': 'a',
        'date_selector': '.timestamp, time'
    },
    'reuters': {
        'url': 'https://www.reuters.com',
        'article_selector': 'article',
        'title_selector': 'h3, .story-title',
        'link_selector': 'a',
        'date_selector': 'time, .date'
    },
    'theguardian': {
        'url': 'https://www.theguardian.com/world',
        'article_selector': 'article',
        'title_selector': 'h3',
        'link_selector': 'a[href*="/world/"]',
        'date_selector': 'time'
    },
    'aljazeera': {
        'url': 'https://www.aljazeera.com',
        'article_selector': 'article',
        'title_selector': 'h3, .article-card__title',
        'link_selector': 'a',
        'date_selector': '.date, time'
    }
}

# Helper function to get config by site name
def get_site_config(site_name):
    """Get configuration for a specific website"""
    if site_name.lower() in WEBSITE_CONFIGS:
        return WEBSITE_CONFIGS[site_name.lower()]
    return None

# Helper function to list all available sites
def list_available_sites():
    """Return list of all configured websites"""
    return list(WEBSITE_CONFIGS.keys())