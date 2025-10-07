"""
Product parser utilities for extracting product information
"""

import re
from typing import Optional, Dict, Any
from bs4 import BeautifulSoup
import logging


class ProductParser:
    """Utility class for parsing product information from HTML"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def extract_title(self, soup: BeautifulSoup) -> str:
        """
        Extract product title from soup
        
        Args:
            soup: BeautifulSoup object of the product page
            
        Returns:
            Product title string
        """
        title_selectors = [
            'h1[data-automation-id="product-title"]',
            'h1.product-title',
            'h1[itemprop="name"]',
            '.prod-ProductTitle',
            'h1'
        ]
        
        for selector in title_selectors:
            title_elem = soup.select_one(selector)
            if title_elem:
                title = title_elem.get_text(strip=True)
                return self._clean_text(title)
        
        return ""
    
    def extract_price(self, soup: BeautifulSoup) -> str:
        """
        Extract product price from soup
        
        Args:
            soup: BeautifulSoup object of the product page
            
        Returns:
            Product price string
        """
        price_selectors = [
            '[data-automation-id="product-price"]',
            '.price-current',
            '.price-main',
            '[itemprop="price"]',
            '.prod-PriceHero .price',
            '.price-group .price-current',
            '.price-display'
        ]
        
        for selector in price_selectors:
            price_elem = soup.select_one(selector)
            if price_elem:
                price = price_elem.get_text(strip=True)
                return self._clean_text(price)
        
        return ""
    
    def extract_brand(self, soup: BeautifulSoup) -> str:
        """
        Extract product brand from soup
        
        Args:
            soup: BeautifulSoup object of the product page
            
        Returns:
            Product brand string
        """
        brand_selectors = [
            '[data-automation-id="product-brand"]',
            '.prod-brandName',
            '[itemprop="brand"]',
            '.brand-name',
            '.product-brand',
            'span[itemprop="brand"]'
        ]
        
        for selector in brand_selectors:
            brand_elem = soup.select_one(selector)
            if brand_elem:
                brand = brand_elem.get_text(strip=True)
                return self._clean_text(brand)
        
        return ""
    
    def extract_sku(self, soup: BeautifulSoup, url: str) -> str:
        """
        Extract product SKU from soup or URL
        
        Args:
            soup: BeautifulSoup object of the product page
            url: Product URL
            
        Returns:
            Product SKU string
        """
        # Try to extract from URL first
        sku = self._extract_sku_from_url(url)
        if sku:
            return sku
        
        # Try to find SKU on page
        sku_selectors = [
            '[data-automation-id="product-sku"]',
            '.prod-productNumber',
            '[itemprop="sku"]',
            '.product-sku',
            '.item-number'
        ]
        
        for selector in sku_selectors:
            sku_elem = soup.select_one(selector)
            if sku_elem:
                sku = sku_elem.get_text(strip=True)
                return self._clean_text(sku)
        
        return ""
    
    def extract_inventory_status(self, soup: BeautifulSoup) -> str:
        """
        Extract inventory status from soup
        
        Args:
            soup: BeautifulSoup object of the product page
            
        Returns:
            Inventory status string
        """
        inventory_selectors = [
            '[data-automation-id="product-availability"]',
            '.prod-ProductAvailability',
            '.availability-status',
            '.in-stock-status',
            '.product-availability'
        ]
        
        for selector in inventory_selectors:
            inv_elem = soup.select_one(selector)
            if inv_elem:
                inventory = inv_elem.get_text(strip=True)
                return self._clean_text(inventory)
        
        # Check for out of stock indicators in text
        page_text = soup.get_text().lower()
        out_of_stock_keywords = ['out of stock', 'agotado', 'no disponible', 'sin stock']
        
        for keyword in out_of_stock_keywords:
            if keyword in page_text:
                return "Out of Stock"
        
        return "Available"
    
    def _extract_sku_from_url(self, url: str) -> Optional[str]:
        """
        Extract SKU from product URL
        
        Args:
            url: Product URL
            
        Returns:
            SKU string or None
        """
        try:
            url_parts = url.split('/')
            if 'ip' in url_parts:
                ip_index = url_parts.index('ip')
                if ip_index + 1 < len(url_parts):
                    return url_parts[ip_index + 1]
            
            # Alternative patterns
            patterns = [
                r'/product/([^/]+)',
                r'/ip/([^/]+)',
                r'/(\d{8,})',  # 8+ digit numbers
            ]
            
            for pattern in patterns:
                match = re.search(pattern, url)
                if match:
                    return match.group(1)
        
        except Exception as e:
            self.logger.warning(f"Error extracting SKU from URL {url}: {e}")
        
        return None
    
    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove common unwanted characters
        text = text.replace('\n', ' ').replace('\t', ' ').replace('\r', ' ')
        
        return text.strip()
