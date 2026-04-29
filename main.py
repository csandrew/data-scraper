#!/usr/bin/env python3
"""
Web Scraper CLI Tool
Usage: python main.py --site bbc --output headlines.csv
       python main.py --url "https://custom-site.com" --output data.csv
"""

import argparse
import sys
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.scraper.news_scraper import NewsScraper
from src.exporters.csv_exporter import CSVExporter
from src.utils.logger import setup_logger
from config.websites import WEBSITE_CONFIGS, get_site_config, list_available_sites

def main():
    parser = argparse.ArgumentParser(description='Web Scraper - Extract data from websites')
    
    # Option 1: Use predefined site
    parser.add_argument('--site', '-s', 
                       choices=list_available_sites(),
                       help=f'Predefined site to scrape. Options: {list_available_sites()}')
    
    # Option 2: Use custom URL
    parser.add_argument('--url', '-u', 
                       help='Custom URL to scrape')
    
    parser.add_argument('--type', '-t', choices=['news', 'product'], default='news',
                       help='Type of scraper to use')
    parser.add_argument('--output', '-o', default='scraped_data.csv',
                       help='Output CSV filename')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    # Validate arguments
    if not args.site and not args.url:
        parser.error("Either --site or --url is required")
    
    if args.site and args.url:
        parser.error("Cannot use both --site and --url. Choose one.")
    
    # Setup logging
    logger = setup_logger('Main', level=logging.DEBUG if args.verbose else logging.INFO)
    
    try:
        # Get URL and config based on input
        if args.site:
            # Use predefined site configuration
            site_config = get_site_config(args.site)
            if not site_config:
                logger.error(f"Site '{args.site}' not found. Available: {list_available_sites()}")
                sys.exit(1)
            
            url = site_config['url']
            scraper_config = site_config
            logger.info(f"Using predefined site: {args.site} ({url})")
        else:
            # Use custom URL with default config
            url = args.url
            scraper_config = None
            logger.info(f"Using custom URL: {url}")
        
        # Select and configure scraper
        if args.type == 'news':
            scraper = NewsScraper(source_config=scraper_config)
        else:
            logger.error("Product scraper not yet implemented")
            sys.exit(1)
        
        # Scrape data
        logger.info(f"Starting scrape...")
        data = scraper.scrape(url)
        
        if not data:
            logger.warning("No data scraped!")
            sys.exit(0)
        
        # Export to CSV
        exporter = CSVExporter()
        
        # Add site name to output filename if using predefined site
        output_filename = args.output
        if args.site and args.output == 'scraped_data.csv':
            output_filename = f"{args.site}_{args.output}"
        
        output_path = exporter.export(data, output_filename)
        
        if output_path:
            logger.info("=" * 50)
            logger.info(f"SUCCESS! Data saved to: {output_path}")
            logger.info(f"Total records: {len(data)}")
            logger.info("=" * 50)
            
            # Show preview of first record
            if data and args.verbose:
                logger.debug(f"Sample data: {data[0]}")
                
            # Show summary of what was scraped
            if args.verbose and len(data) > 0:
                print("\n" + "=" * 60)
                print("SCRAPING SUMMARY")
                print("=" * 60)
                print(f"Site: {args.site if args.site else 'Custom URL'}")
                print(f"URL: {url}")
                print(f"Articles found: {len(data)}")
                print(f"Output file: {output_path}")
                print("\nFirst 3 articles:")
                for i, article in enumerate(data[:3], 1):
                    print(f"\n{i}. {article.get('title', 'No title')[:80]}")
                    if article.get('link'):
                        print(f"   Link: {article['link'][:60]}")
                print("=" * 60)
        else:
            logger.error("Failed to export data")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        sys.exit(1)
    finally:
        if 'scraper' in locals():
            scraper.close()

if __name__ == '__main__':
    main()