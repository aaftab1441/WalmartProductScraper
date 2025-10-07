"""
Configuration settings for the scraper
"""

import os
from typing import Dict, Any


class Config:
    """Configuration class for scraper settings"""
    
    # Default settings
    DEFAULT_CONFIG = {
        'base_delay': 1.5,
        'max_retries': 3,
        'timeout': 30,
        'user_agent_rotation': True,
        'randomize_delay': True,
        'min_delay': 0.5,
        'max_delay': 2.0,
        'log_level': 'INFO',
        'output_dir': 'data',
        'csv_filename': 'products.csv',
        'json_filename': 'products.json',
        'log_filename': 'scraper.log'
    }
    
    def __init__(self, config_dict: Dict[str, Any] = None):
        """
        Initialize configuration
        
        Args:
            config_dict: Optional configuration dictionary
        """
        self.config = self.DEFAULT_CONFIG.copy()
        
        if config_dict:
            self.config.update(config_dict)
        
        # Override with environment variables if present
        self._load_from_env()
    
    def _load_from_env(self):
        """Load configuration from environment variables"""
        env_mappings = {
            'WALMART_SCRAPER_BASE_DELAY': ('base_delay', float),
            'WALMART_SCRAPER_MAX_RETRIES': ('max_retries', int),
            'WALMART_SCRAPER_TIMEOUT': ('timeout', int),
            'WALMART_SCRAPER_OUTPUT_DIR': ('output_dir', str),
            'WALMART_SCRAPER_LOG_LEVEL': ('log_level', str)
        }
        
        for env_var, (config_key, converter) in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                try:
                    self.config[config_key] = converter(value)
                except ValueError:
                    pass  # Skip invalid environment variable values
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value
        
        Args:
            key: Configuration key
            value: Value to set
        """
        self.config[key] = value
    
    def get_output_filepath(self, file_type: str) -> str:
        """
        Get full output filepath
        
        Args:
            file_type: Type of file ('csv', 'json', 'log')
            
        Returns:
            Full filepath
        """
        output_dir = self.get('output_dir', 'data')
        
        if file_type == 'csv':
            filename = self.get('csv_filename', 'products.csv')
        elif file_type == 'json':
            filename = self.get('json_filename', 'products.json')
        elif file_type == 'log':
            filename = self.get('log_filename', 'scraper.log')
        else:
            raise ValueError(f"Unknown file type: {file_type}")
        
        return os.path.join(output_dir, filename)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Get configuration as dictionary
        
        Returns:
            Configuration dictionary
        """
        return self.config.copy()
    
    def update(self, config_dict: Dict[str, Any]) -> None:
        """
        Update configuration with new values
        
        Args:
            config_dict: Dictionary with new configuration values
        """
        self.config.update(config_dict)
