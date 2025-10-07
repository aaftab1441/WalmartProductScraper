"""
File utilities for handling data export and file operations
"""

import os
import json
import csv
import pandas as pd
from typing import List, Dict, Any
import logging


class FileUtils:
    """Utility class for file operations"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def ensure_directory(self, filepath: str) -> None:
        """
        Ensure directory exists for the given filepath
        
        Args:
            filepath: Path to file
        """
        directory = os.path.dirname(filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
            self.logger.info(f"Created directory: {directory}")
    
    def save_to_csv(self, data: List[Dict[str, Any]], filepath: str) -> bool:
        """
        Save data to CSV file
        
        Args:
            data: List of dictionaries to save
            filepath: Output CSV file path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.ensure_directory(filepath)
            
            if not data:
                self.logger.warning("No data to save to CSV")
                return False
            
            df = pd.DataFrame(data)
            df.to_csv(filepath, index=False, encoding='utf-8')
            self.logger.info(f"Data saved to CSV: {filepath}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving to CSV {filepath}: {e}")
            return False
    
    def save_to_json(self, data: List[Dict[str, Any]], filepath: str) -> bool:
        """
        Save data to JSON file
        
        Args:
            data: List of dictionaries to save
            filepath: Output JSON file path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.ensure_directory(filepath)
            
            if not data:
                self.logger.warning("No data to save to JSON")
                return False
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Data saved to JSON: {filepath}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving to JSON {filepath}: {e}")
            return False
    
    def load_from_json(self, filepath: str) -> List[Dict[str, Any]]:
        """
        Load data from JSON file
        
        Args:
            filepath: JSON file path
            
        Returns:
            List of dictionaries or empty list if error
        """
        try:
            if not os.path.exists(filepath):
                self.logger.warning(f"JSON file not found: {filepath}")
                return []
            
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.logger.info(f"Data loaded from JSON: {filepath}")
            return data
            
        except Exception as e:
            self.logger.error(f"Error loading from JSON {filepath}: {e}")
            return []
    
    def get_file_size(self, filepath: str) -> int:
        """
        Get file size in bytes
        
        Args:
            filepath: Path to file
            
        Returns:
            File size in bytes, 0 if file doesn't exist
        """
        try:
            if os.path.exists(filepath):
                return os.path.getsize(filepath)
            return 0
        except Exception as e:
            self.logger.error(f"Error getting file size {filepath}: {e}")
            return 0
    
    def format_file_size(self, size_bytes: int) -> str:
        """
        Format file size in human readable format
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Formatted size string
        """
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f} {size_names[i]}"
