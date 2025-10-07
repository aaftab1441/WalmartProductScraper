"""
Pagination parser utilities for extracting page information
"""

import re
from typing import List
from bs4 import BeautifulSoup
import logging


class PaginationParser:
    """Utility class for parsing pagination information"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def get_total_pages(self, soup: BeautifulSoup) -> int:
        """
        Extract total number of pages from pagination
        
        Args:
            soup: BeautifulSoup object of the category page
            
        Returns:
            Total number of pages
        """
        try:
            # Method 1: Look for pagination nav
            pagination = soup.find('nav', {'aria-label': 'Pagination'})
            if pagination:
                page_links = pagination.find_all('a', {'data-automation-id': 'pagination-link'})
                if page_links:
                    page_numbers = []
                    for link in page_links:
                        text = link.text.strip()
                        if text.isdigit():
                            page_numbers.append(int(text))
                    
                    if page_numbers:
                        return max(page_numbers)
            
            # Method 2: Look for pagination indicators in text
            page_indicators = soup.find_all(string=lambda text: text and 'página' in text.lower() and 'de' in text.lower())
            for indicator in page_indicators:
                numbers = re.findall(r'\d+', indicator)
                if len(numbers) >= 2:
                    return int(numbers[-1])
            
            # Method 3: Look for "Page X of Y" patterns
            page_patterns = [
                r'página\s+(\d+)\s+de\s+(\d+)',
                r'page\s+(\d+)\s+of\s+(\d+)',
                r'(\d+)\s*/\s*(\d+)'
            ]
            
            page_text = soup.get_text()
            for pattern in page_patterns:
                matches = re.findall(pattern, page_text, re.IGNORECASE)
                if matches:
                    return int(matches[-1][1])  # Return the "total" number
            
            # Method 4: Look for "Next" button or similar indicators
            next_button = soup.find('a', string=re.compile(r'next|siguiente', re.IGNORECASE))
            if next_button:
                # If there's a next button, there are likely multiple pages
                # Try to find page numbers in the same area
                pagination_area = next_button.find_parent()
                if pagination_area:
                    page_numbers = re.findall(r'\d+', pagination_area.get_text())
                    if page_numbers:
                        return max(int(num) for num in page_numbers if int(num) > 0)
            
            self.logger.warning("Could not determine total pages, defaulting to 1")
            return 1
            
        except Exception as e:
            self.logger.warning(f"Error determining total pages: {e}")
            return 1
    
    def extract_product_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """
        Extract product links from a category page
        
        Args:
            soup: BeautifulSoup object of the category page
            base_url: Base URL for resolving relative links
            
        Returns:
            List of product URLs
        """
        from urllib.parse import urljoin
        
        product_links = []
        
        try:
            # Method 1: Look for product containers with links
            product_containers = soup.find_all(['div', 'article'], class_=lambda x: x and any(
                keyword in x.lower() for keyword in ['product', 'item', 'tile', 'card']
            ))
            
            for container in product_containers:
                links = container.find_all('a', href=True)
                for link in links:
                    href = link.get('href')
                    if href and self._is_product_link(href):
                        full_url = urljoin(base_url, href)
                        if full_url not in product_links:
                            product_links.append(full_url)
            
            # Method 2: Direct search for product links if containers didn't work
            if not product_links:
                all_links = soup.find_all('a', href=True)
                for link in all_links:
                    href = link.get('href')
                    if href and self._is_product_link(href):
                        full_url = urljoin(base_url, href)
                        if full_url not in product_links:
                            product_links.append(full_url)
            
            self.logger.info(f"Found {len(product_links)} product links on page")
            
        except Exception as e:
            self.logger.error(f"Error extracting product links: {e}")
        
        return product_links
    
    def _is_product_link(self, href: str) -> bool:
        """
        Check if a link appears to be a product link
        
        Args:
            href: Link href attribute
            
        Returns:
            True if link appears to be a product link
        """
        if not href:
            return False
        
        # Product link patterns
        product_patterns = [
            '/product/',
            '/ip/',
            '/item/',
            '/p/',
            r'/\d{8,}',  # 8+ digit numbers (common for product IDs)
        ]
        
        for pattern in product_patterns:
            if re.search(pattern, href):
                return True
        
        # Exclude non-product links
        exclude_patterns = [
            '/category/',
            '/browse/',
            '/search/',
            '/cart/',
            '/checkout/',
            '/account/',
            '/help/',
            '/about/',
            '.jpg', '.png', '.gif', '.css', '.js'
        ]
        
        for pattern in exclude_patterns:
            if pattern in href:
                return False
        
        return False
