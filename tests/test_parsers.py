"""
Unit tests for parser utilities
"""

import pytest
from bs4 import BeautifulSoup
from src.parsers.product_parser import ProductParser
from src.parsers.pagination_parser import PaginationParser


class TestProductParser:
    """Test cases for ProductParser"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.parser = ProductParser()
    
    def test_extract_title(self):
        """Test title extraction"""
        html = '''
        <html>
            <body>
                <h1 data-automation-id="product-title">Test Product Title</h1>
            </body>
        </html>
        '''
        soup = BeautifulSoup(html, 'lxml')
        title = self.parser.extract_title(soup)
        assert title == "Test Product Title"
    
    def test_extract_title_fallback(self):
        """Test title extraction with fallback selector"""
        html = '''
        <html>
            <body>
                <h1>Fallback Product Title</h1>
            </body>
        </html>
        '''
        soup = BeautifulSoup(html, 'lxml')
        title = self.parser.extract_title(soup)
        assert title == "Fallback Product Title"
    
    def test_extract_price(self):
        """Test price extraction"""
        html = '''
        <html>
            <body>
                <span data-automation-id="product-price">$29.99</span>
            </body>
        </html>
        '''
        soup = BeautifulSoup(html, 'lxml')
        price = self.parser.extract_price(soup)
        assert price == "$29.99"
    
    def test_extract_brand(self):
        """Test brand extraction"""
        html = '''
        <html>
            <body>
                <span data-automation-id="product-brand">Test Brand</span>
            </body>
        </html>
        '''
        soup = BeautifulSoup(html, 'lxml')
        brand = self.parser.extract_brand(soup)
        assert brand == "Test Brand"
    
    def test_extract_sku_from_url(self):
        """Test SKU extraction from URL"""
        url = "https://www.walmart.com.mx/ip/12345678/test-product"
        soup = BeautifulSoup('<html></html>', 'lxml')
        sku = self.parser.extract_sku(soup, url)
        assert sku == "12345678"
    
    def test_extract_sku_from_page(self):
        """Test SKU extraction from page content"""
        html = '''
        <html>
            <body>
                <span data-automation-id="product-sku">SKU123456</span>
            </body>
        </html>
        '''
        soup = BeautifulSoup(html, 'lxml')
        sku = self.parser.extract_sku(soup, "")
        assert sku == "SKU123456"
    
    def test_extract_inventory_available(self):
        """Test inventory extraction for available product"""
        html = '''
        <html>
            <body>
                <span data-automation-id="product-availability">Disponible</span>
            </body>
        </html>
        '''
        soup = BeautifulSoup(html, 'lxml')
        inventory = self.parser.extract_inventory_status(soup)
        assert inventory == "Disponible"
    
    def test_extract_inventory_out_of_stock(self):
        """Test inventory extraction for out of stock product"""
        html = '''
        <html>
            <body>
                <p>Este producto está agotado</p>
            </body>
        </html>
        '''
        soup = BeautifulSoup(html, 'lxml')
        inventory = self.parser.extract_inventory_status(soup)
        assert inventory == "Out of Stock"
    
    def test_clean_text(self):
        """Test text cleaning functionality"""
        dirty_text = "  Test\n\tProduct\r\n  "
        clean_text = self.parser._clean_text(dirty_text)
        assert clean_text == "Test Product"


class TestPaginationParser:
    """Test cases for PaginationParser"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.parser = PaginationParser()
    
    def test_get_total_pages_from_pagination(self):
        """Test total pages extraction from pagination nav"""
        html = '''
        <html>
            <body>
                <nav aria-label="Pagination">
                    <a data-automation-id="pagination-link">1</a>
                    <a data-automation-id="pagination-link">2</a>
                    <a data-automation-id="pagination-link">3</a>
                    <a data-automation-id="pagination-link">4</a>
                    <a data-automation-id="pagination-link">5</a>
                </nav>
            </body>
        </html>
        '''
        soup = BeautifulSoup(html, 'lxml')
        total_pages = self.parser.get_total_pages(soup)
        assert total_pages == 5
    
    def test_get_total_pages_from_text(self):
        """Test total pages extraction from text"""
        html = '''
        <html>
            <body>
                <p>Página 1 de 8</p>
            </body>
        </html>
        '''
        soup = BeautifulSoup(html, 'lxml')
        total_pages = self.parser.get_total_pages(soup)
        assert total_pages == 8
    
    def test_get_total_pages_default(self):
        """Test total pages extraction when no pagination found"""
        html = '''
        <html>
            <body>
                <p>No pagination here</p>
            </body>
        </html>
        '''
        soup = BeautifulSoup(html, 'lxml')
        total_pages = self.parser.get_total_pages(soup)
        assert total_pages == 1
    
    def test_extract_product_links(self):
        """Test product links extraction"""
        html = '''
        <html>
            <body>
                <div class="product-item">
                    <a href="/ip/12345678/test-product-1">Product 1</a>
                </div>
                <div class="product-item">
                    <a href="/ip/87654321/test-product-2">Product 2</a>
                </div>
                <a href="/category/not-a-product">Not a Product</a>
            </body>
        </html>
        '''
        soup = BeautifulSoup(html, 'lxml')
        base_url = "https://www.walmart.com.mx"
        links = self.parser.extract_product_links(soup, base_url)
        
        expected_links = [
            "https://www.walmart.com.mx/ip/12345678/test-product-1",
            "https://www.walmart.com.mx/ip/87654321/test-product-2"
        ]
        
        assert len(links) == 2
        assert all(link in expected_links for link in links)
    
    def test_is_product_link(self):
        """Test product link detection"""
        # Valid product links
        assert self.parser._is_product_link("/ip/12345678/test-product")
        assert self.parser._is_product_link("/product/12345678")
        assert self.parser._is_product_link("/item/12345678")
        
        # Invalid links
        assert not self.parser._is_product_link("/category/ferreteria")
        assert not self.parser._is_product_link("/search?q=test")
        assert not self.parser._is_product_link("/cart")
        assert not self.parser._is_product_link("image.jpg")


if __name__ == "__main__":
    pytest.main([__file__])
