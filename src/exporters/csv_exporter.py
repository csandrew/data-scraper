import csv
import os
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from src.utils.logger import setup_logger
from config.settings import ScraperConfig

class CSVExporter:
    """Handle CSV export operations with validation and error handling"""
    
    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir or ScraperConfig.OUTPUT_DIR
        self.logger = setup_logger('CSVExporter')
        self._ensure_output_directory()
    
    def _ensure_output_directory(self):
        """Create output directory if it doesn't exist"""
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
        self.logger.info(f"Output directory ready: {self.output_dir}")
    
    def export(self, data: List[Dict[str, Any]], filename: str, append_timestamp: bool = True):
        """Export data to CSV file"""
        
        if not data:
            self.logger.warning("No data to export")
            return None
        
        if append_timestamp:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name, ext = os.path.splitext(filename)
            filename = f"{name}_{timestamp}{ext}"
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            # Get all unique fieldnames from the data
            fieldnames = set()
            for row in data:
                fieldnames.update(row.keys())
            fieldnames = sorted(list(fieldnames))
            
            with open(filepath, 'w', newline='', encoding=ScraperConfig.CSV_ENCODING) as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            
            self.logger.info(f"Successfully exported {len(data)} rows to {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Failed to export CSV: {str(e)}")
            raise
    
    def export_with_pandas(self, data: List[Dict[str, Any]], filename: str):
        """Alternative export using pandas (handles complex data better)"""
        try:
            import pandas as pd
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name, ext = os.path.splitext(filename)
            filename = f"{name}_{timestamp}{ext}"
            filepath = os.path.join(self.output_dir, filename)
            
            df = pd.DataFrame(data)
            df.to_csv(filepath, index=False, encoding=ScraperConfig.CSV_ENCODING)
            
            self.logger.info(f"Exported {len(data)} rows using pandas to {filepath}")
            return filepath
            
        except ImportError:
            self.logger.warning("Pandas not available, falling back to standard CSV export")
            return self.export(data, filename, append_timestamp)