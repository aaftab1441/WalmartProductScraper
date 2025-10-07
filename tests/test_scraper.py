"""
Unit tests for main scraper functionality
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.scraper import WalmartScraper, Product


class TestWalmartScraper:
    """Test cases for WalmartScraper"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.scraper = WalmartScraper(base_delay=0.1, max_retries=1)
    
    def test_init(self):
        """Test scraper initialization"""
        assert self.scraper.base_delay == 0.1
        assert self.scraper.max_retries == 1
        assert self.scraper.products == []
        assert self.scraper.session is not None
    
    def test_setup_logging(self):
        """Test logging setup"""
        # Check that logger is created
        assert self.scraper.logger is not None
    
    def test_setup_session(self):
        """Test session setup"""
        # Check that headers are set
        assert 'User-Agent' in self.scraper.session.headers
        assert 'Accept' in self.scraper.session.headers
    
    @patch('src.scraper.requests.Session.get')
    def test_make_request_success(self, mock_get):
        """Test successful request"""
        # Mock successful response
        mock_response = Mock()
        mock_response.content = b'<html><body>Test</body></html>'
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        soup = self.scraper._make_request("https://example.com")
        
        assert soup is not None
        assert soup.find('body') is not None
    
    @patch('src.scraper.time.sleep')
    @patch('src.scraper.random.uniform')
    @patch('src.scraper.requests.Session.get')
    def test_make_request_failure(self, mock_get, mock_uniform, mock_sleep):
        """Test failed request"""
        # Mock random delay
        mock_uniform.return_value = 0.1
        # Mock failed response
        mock_get.side_effect = Exception("Connection error")
        
        # The scraper should return None after all retries fail
        soup = self.scraper._make_request("https://example.com")
        
        assert soup is None
        # Verify that get was called max_retries times
        assert mock_get.call_count == self.scraper.max_retries
    
    @patch('src.scraper.time.sleep')
    @patch('src.scraper.random.uniform')
    @patch('src.scraper.requests.Session.get')
    def test_make_request_retry(self, mock_get, mock_uniform, mock_sleep):
        """Test request retry logic"""
        # Mock random delay
        mock_uniform.return_value = 0.1
        # Mock first failure, then success
        mock_response = Mock()
        mock_response.content = b'<html><body>Test</body></html>'
        mock_response.raise_for_status.return_value = None
        
        mock_get.side_effect = [Exception("First attempt failed"), mock_response]
        
        soup = self.scraper._make_request("https://example.com")
        
        assert soup is not None
        assert mock_get.call_count == 2
    
    def test_get_summary(self):
        """Test summary generation"""
        # Add some test products
        self.scraper.products = [
            Product("SKU1", "MODEL1", "$10", "Available", "url1", "Product 1", "Brand A"),
            Product("SKU2", "MODEL2", "$20", "Out of Stock", "url2", "Product 2", "Brand B"),
            Product("SKU3", "MODEL3", "$30", "Available", "url3", "Product 3", "Brand A"),
        ]
        
        summary = self.scraper.get_summary()
        
        assert summary['total_products'] == 3
        assert summary['available_products'] == 2
        assert summary['out_of_stock_products'] == 1
        assert summary['unique_brands'] == 2


class TestProduct:
    """Test cases for Product dataclass"""
    
    def test_product_creation(self):
        """Test product creation"""
        product = Product(
            sku="TEST123",
            model="MODEL123",
            price="$29.99",
            inventory="Available",
            url="https://example.com/product",
            title="Test Product",
            brand="Test Brand"
        )
        
        assert product.sku == "TEST123"
        assert product.model == "MODEL123"
        assert product.price == "$29.99"
        assert product.inventory == "Available"
        assert product.url == "https://example.com/product"
        assert product.title == "Test Product"
        assert product.brand == "Test Brand"
    
    def test_product_asdict(self):
        """Test product to dictionary conversion"""
        from dataclasses import asdict
        
        product = Product(
            sku="TEST123",
            model="MODEL123",
            price="$29.99",
            inventory="Available",
            url="https://example.com/product",
            title="Test Product",
            brand="Test Brand"
        )
        
        product_dict = asdict(product)
        
        assert isinstance(product_dict, dict)
        assert product_dict['sku'] == "TEST123"
        assert product_dict['title'] == "Test Product"


if __name__ == "__main__":
    pytest.main([__file__])
