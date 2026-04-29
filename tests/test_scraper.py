"""
Unit tests and integration tests for the web scraper
Run with: pytest tests/test_scraper.py -v
"""

import unittest
import os
import tempfile
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.scraper.news_scraper import NewsScraper
from src.exporters.csv_exporter import CSVExporter
from src.utils.logger import setup_logger

class TestNewsScraper(unittest.TestCase):
    """Test cases for NewsScraper"""
    
    def setUp(self):
        """Setup before each test"""
        self.logger = setup_logger('Test')
        self.scraper = NewsScraper()
        
    def tearDown(self):
        """Cleanup after each test"""
        self.scraper.close()
    
    def test_fetch_page_success(self):
        """Test successful page fetch"""
        # Use a reliable test URL (BBC is usually up)
        html = self.scraper.fetch_page("https://www.bbc.com/news")
        self.assertIsNotNone(html)
        self.assertGreater(len(html), 1000)  # Should have substantial content
        self.logger.info("✅ test_fetch_page_success passed")
    
    def test_fetch_page_invalid_url(self):
        """Test handling of invalid URL"""
        with self.assertRaises(Exception):
            self.scraper.fetch_page("https://this-domain-definitely-does-not-exist-12345.com")
        self.logger.info("✅ test_fetch_page_invalid_url passed")
    
    def test_parse_returns_list(self):
        """Test parse method returns a list"""
        # First fetch real data
        html = self.scraper.fetch_page("https://www.bbc.com/news")
        results = self.scraper.parse(html)
        
        # Should return a list (possibly empty, but should be list)
        self.assertIsInstance(results, list)
        self.logger.info(f"✅ test_parse_returns_list passed - found {len(results)} articles")
    
    def test_scrape_complete_workflow(self):
        """Test complete scraping workflow"""
        results = self.scraper.scrape("https://www.bbc.com/news")
        
        # Should return list with article dictionaries
        self.assertIsInstance(results, list)
        
        if len(results) > 0:
            # Each article should have required fields
            first_article = results[0]
            self.assertIn('title', first_article)
            self.assertIn('link', first_article)
            self.assertIn('source_url', first_article)
            self.assertIn('scrape_timestamp', first_article)
            
        self.logger.info(f"✅ test_scrape_complete_workflow passed - scraped {len(results)} articles")

class TestCSVExporter(unittest.TestCase):
    """Test cases for CSVExporter"""
    
    def setUp(self):
        """Setup temporary directory for tests"""
        self.temp_dir = tempfile.mkdtemp()
        self.exporter = CSVExporter(output_dir=self.temp_dir)
        
    def test_export_empty_data(self):
        """Test exporting empty data"""
        result = self.exporter.export([], "empty.csv")
        self.assertIsNone(result)
        self.logger.info("✅ test_export_empty_data passed")
    
    def test_export_valid_data(self):
        """Test exporting valid data"""
        test_data = [
            {'title': 'Article 1', 'link': 'https://example.com/1', 'date': '2024-01-01'},
            {'title': 'Article 2', 'link': 'https://example.com/2', 'date': '2024-01-02'}
        ]
        
        result = self.exporter.export(test_data, "test_data.csv", append_timestamp=False)
        
        # Check file was created
        self.assertIsNotNone(result)
        self.assertTrue(os.path.exists(result))
        
        # Check file content
        with open(result, 'r', encoding='utf-8-sig') as f:
            content = f.read()
            self.assertIn('Article 1', content)
            self.assertIn('Article 2', content)
            
        self.logger.info(f"✅ test_export_valid_data passed - saved to {result}")
    
    def test_export_with_timestamp(self):
        """Test export adds timestamp to filename"""
        test_data = [{'test': 'data'}]
        result = self.exporter.export(test_data, "timed_test.csv", append_timestamp=True)
        
        # Filename should have timestamp
        filename = os.path.basename(result)
        self.assertNotEqual(filename, "timed_test.csv")
        self.assertIn("timed_test_", filename)
        
        self.logger.info(f"✅ test_export_with_timestamp passed - filename: {filename}")

class TestIntegration(unittest.TestCase):
    """Integration tests - actual scraping and exporting"""
    
    def test_scrape_and_export_real_site(self):
        """Test complete flow: scrape real site and export to CSV"""
        
        # Setup
        temp_dir = tempfile.mkdtemp()
        scraper = NewsScraper()
        exporter = CSVExporter(output_dir=temp_dir)
        
        try:
            # Scrape
            data = scraper.scrape("https://www.bbc.com/news")
            
            if len(data) > 0:
                # Export
                filepath = exporter.export(data[:10], "integration_test.csv", append_timestamp=False)
                
                # Verify
                self.assertTrue(os.path.exists(filepath))
                self.assertGreater(os.path.getsize(filepath), 0)
                
                # Check CSV can be read
                import csv
                with open(filepath, 'r', encoding='utf-8-sig') as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)
                    self.assertGreater(len(rows), 0)
                
                self.logger.info(f"✅ Integration test passed - {len(data)} articles to {filepath}")
            else:
                self.logger.warning("Integration test skipped - no data scraped")
                
        finally:
            scraper.close()

# Quick test runner function
def run_quick_test():
    """Quick test function (not using unittest framework)"""
    print("\n=== Running Quick Test ===\n")
    
    # Test 1: Scrape BBC News
    print("1. Testing BBC News scraper...")
    scraper = NewsScraper()
    data = scraper.scrape("https://www.bbc.com/news")
    
    if data:
        print(f"   ✅ Scraped {len(data)} articles")
        print(f"   📰 First article: {data[0].get('title', 'No title')[:50]}...")
        
        # Test 2: Export to CSV
        print("\n2. Testing CSV export...")
        exporter = CSVExporter()
        filepath = exporter.export(data[:5], "quick_test.csv")
        
        if filepath:
            print(f"   ✅ Exported to {filepath}")
            
            # Show file content
            import csv
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                row_count = sum(1 for _ in reader)
                print(f"   📊 {row_count} rows written")
    else:
        print("   ❌ No data scraped - check internet connection")
    
    scraper.close()
    print("\n=== Quick Test Complete ===\n")

if __name__ == '__main__':
    # If run directly, run quick test
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--quick', action='store_true', help='Run quick test')
    parser.add_argument('--unittest', action='store_true', help='Run unittest')
    args = parser.parse_args()
    
    if args.quick:
        run_quick_test()
    elif args.unittest:
        unittest.main(argv=[''], verbosity=2, exit=False)
    else:
        print("Usage:")
        print("  python tests/test_scraper.py --quick     # Run quick integration test")
        print("  python tests/test_scraper.py --unittest  # Run all unit tests")
        print("  python tests/test_scraper.py             # Show this help")