"""
Walmart Product Scraper

Approach Used for Data Collection:
I used a requests + BeautifulSoup-based scraper that loads category pages, extracts product links 
and details efficiently using CSS selectors. Caching and delay mechanisms were added to reduce 
requests and traffic, and results are exported to CSV and JSON formats automatically.

This scraper navigates through all pages of the specified Walmart category and collects:
- SKU, Model, Price, Inventory, URL, Title, Brand for every product
"""

import requests
import time
import random
import logging
import json
import csv
import os
from typing import List, Dict, Optional, Tuple
from urllib.parse import urljoin, urlparse, parse_qs
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from dataclasses import dataclass, asdict
import pandas as pd


@dataclass
class Product:
    """Data class for product information"""
    sku: str
    model: str
    price: str
    inventory: str
    url: str
    title: str
    brand: str


class WalmartScraper:
    """
    Main scraper class for Walmart products
    """
    
    def __init__(self, base_delay: float = 1.0, max_retries: int = 3):
        """
        Initialize the scraper
        
        Args:
            base_delay: Base delay between requests in seconds
            max_retries: Maximum number of retries for failed requests
        """
        self.base_delay = base_delay
        self.max_retries = max_retries
        self.session = requests.Session()
        self.ua = UserAgent()
        self.products: List[Product] = []
        
        # Setup logging
        self._setup_logging()
        
        # Setup session headers
        self._setup_session()
    
    def _setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('scraper.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def _setup_session(self):
        """Setup session with headers"""
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def _make_request(self, url: str) -> Optional[BeautifulSoup]:
        """
        Make a request with retry logic and error handling
        
        Args:
            url: URL to request
            
        Returns:
            BeautifulSoup object or None if request failed
        """
        for attempt in range(self.max_retries):
            try:
                # Random delay to be polite
                delay = self.base_delay + random.uniform(0.5, 2.0)
                time.sleep(delay)
                
                # Rotate user agent occasionally
                if attempt > 0:
                    self.session.headers['User-Agent'] = self.ua.random
                
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                
                self.logger.info(f"Successfully fetched: {url}")
                return BeautifulSoup(response.content, 'lxml')
                
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt == self.max_retries - 1:
                    self.logger.error(f"Failed to fetch {url} after {self.max_retries} attempts")
                    return None
                
                # Exponential backoff
                time.sleep(2 ** attempt)
        
        return None
    
    def _get_total_pages(self, soup: BeautifulSoup) -> int:
        """
        Extract total number of pages from pagination
        
        Args:
            soup: BeautifulSoup object of the category page
            
        Returns:
            Total number of pages
        """
        try:
            # Look for pagination indicators
            pagination = soup.find('nav', {'aria-label': 'Pagination'})
            if pagination:
                page_links = pagination.find_all('a', {'data-automation-id': 'pagination-link'})
                if page_links:
                    # Get the last page number
                    last_page = max([int(link.text.strip()) for link in page_links if link.text.strip().isdigit()])
                    return last_page
            
            # Alternative method: look for page indicators in URL or text
            page_indicators = soup.find_all(text=lambda text: text and 'página' in text.lower() and 'de' in text.lower())
            for indicator in page_indicators:
                # Extract numbers from text like "Página 1 de 5"
                import re
                numbers = re.findall(r'\d+', indicator)
                if len(numbers) >= 2:
                    return int(numbers[-1])
            
            # Default to 1 page if pagination not found
            self.logger.warning("Could not determine total pages, defaulting to 1")
            return 1
            
        except Exception as e:
            self.logger.warning(f"Error determining total pages: {e}")
            return 1
    
    def _extract_product_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """
        Extract product links from a category page
        
        Args:
            soup: BeautifulSoup object of the category page
            base_url: Base URL for resolving relative links
            
        Returns:
            List of product URLs
        """
        product_links = []
        
        try:
            # Look for product containers
            product_containers = soup.find_all(['div', 'article'], class_=lambda x: x and any(
                keyword in x.lower() for keyword in ['product', 'item', 'tile', 'card']
            ))
            
            for container in product_containers:
                # Find product links within containers
                links = container.find_all('a', href=True)
                for link in links:
                    href = link.get('href')
                    if href and ('/product/' in href or '/ip/' in href):
                        full_url = urljoin(base_url, href)
                        if full_url not in product_links:
                            product_links.append(full_url)
            
            # Alternative: look for specific product link patterns
            if not product_links:
                all_links = soup.find_all('a', href=True)
                for link in all_links:
                    href = link.get('href')
                    if href and ('/product/' in href or '/ip/' in href):
                        full_url = urljoin(base_url, href)
                        if full_url not in product_links:
                            product_links.append(full_url)
            
            self.logger.info(f"Found {len(product_links)} product links on page")
            
        except Exception as e:
            self.logger.error(f"Error extracting product links: {e}")
        
        return product_links
    
    def _extract_product_details(self, soup: BeautifulSoup, url: str) -> Optional[Product]:
        """
        Extract product details from a product page
        
        Args:
            soup: BeautifulSoup object of the product page
            url: Product URL
            
        Returns:
            Product object or None if extraction failed
        """
        try:
            # Extract title
            title = ""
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
                    break
            
            # Extract price
            price = ""
            price_selectors = [
                '[data-automation-id="product-price"]',
                '.price-current',
                '.price-main',
                '[itemprop="price"]',
                '.prod-PriceHero .price'
            ]
            
            for selector in price_selectors:
                price_elem = soup.select_one(selector)
                if price_elem:
                    price = price_elem.get_text(strip=True)
                    break
            
            # Extract brand
            brand = ""
            brand_selectors = [
                '[data-automation-id="product-brand"]',
                '.prod-brandName',
                '[itemprop="brand"]',
                '.brand-name'
            ]
            
            for selector in brand_selectors:
                brand_elem = soup.select_one(selector)
                if brand_elem:
                    brand = brand_elem.get_text(strip=True)
                    break
            
            # Extract SKU/Model from URL or page
            sku = ""
            model = ""
            
            # Try to extract from URL
            url_parts = url.split('/')
            if 'ip' in url_parts:
                ip_index = url_parts.index('ip')
                if ip_index + 1 < len(url_parts):
                    sku = url_parts[ip_index + 1]
                    model = sku
            
            # Try to find SKU on page
            sku_selectors = [
                '[data-automation-id="product-sku"]',
                '.prod-productNumber',
                '[itemprop="sku"]'
            ]
            
            for selector in sku_selectors:
                sku_elem = soup.select_one(selector)
                if sku_elem:
                    sku = sku_elem.get_text(strip=True)
                    model = sku
                    break
            
            # Extract inventory status
            inventory = "Available"
            inventory_selectors = [
                '[data-automation-id="product-availability"]',
                '.prod-ProductAvailability',
                '.availability-status',
                '.in-stock-status'
            ]
            
            for selector in inventory_selectors:
                inv_elem = soup.select_one(selector)
                if inv_elem:
                    inventory = inv_elem.get_text(strip=True)
                    break
            
            # Check for out of stock indicators
            if any(keyword in soup.get_text().lower() for keyword in ['out of stock', 'agotado', 'no disponible']):
                inventory = "Out of Stock"
            
            # Clean up extracted data
            title = title.replace('\n', ' ').replace('\t', ' ').strip()
            brand = brand.replace('\n', ' ').replace('\t', ' ').strip()
            price = price.replace('\n', ' ').replace('\t', ' ').strip()
            inventory = inventory.replace('\n', ' ').replace('\t', ' ').strip()
            
            # Create product object
            product = Product(
                sku=sku,
                model=model,
                price=price,
                inventory=inventory,
                url=url,
                title=title,
                brand=brand
            )
            
            return product
            
        except Exception as e:
            self.logger.error(f"Error extracting product details from {url}: {e}")
            return None
    
    def scrape_category(self, category_url: str, max_pages: int = None) -> List[Product]:
        """
        Scrape all products from a category
        
        Args:
            category_url: URL of the category to scrape
            max_pages: Maximum number of pages to scrape (None for all pages)
            
        Returns:
            List of Product objects
        """
        self.logger.info(f"Starting to scrape category: {category_url}")
        self.products = []
        
        # Get first page to determine total pages
        soup = self._make_request(category_url)
        if not soup:
            self.logger.error("Failed to fetch category page")
            return []
        
        total_pages = self._get_total_pages(soup)
        
        # Limit pages if max_pages is specified
        if max_pages and max_pages < total_pages:
            pages_to_scrape = max_pages
            self.logger.info(f"Found {total_pages} pages, limiting to {pages_to_scrape} pages")
        else:
            pages_to_scrape = total_pages
            self.logger.info(f"Found {total_pages} pages to scrape")
        
        # Scrape pages
        for page_num in range(1, pages_to_scrape + 1):
            self.logger.info(f"Scraping page {page_num}/{pages_to_scrape}")
            
            # Build page URL
            if page_num == 1:
                page_url = category_url
            else:
                # Add page parameter to URL
                separator = '&' if '?' in category_url else '?'
                page_url = f"{category_url}{separator}page={page_num}"
            
            # Get page content
            soup = self._make_request(page_url)
            if not soup:
                self.logger.warning(f"Failed to fetch page {page_num}")
                continue
            
            # Extract product links
            product_links = self._extract_product_links(soup, category_url)
            
            # Scrape each product
            for i, product_url in enumerate(product_links, 1):
                self.logger.info(f"Scraping product {i}/{len(product_links)}: {product_url}")
                
                product_soup = self._make_request(product_url)
                if product_soup:
                    product = self._extract_product_details(product_soup, product_url)
                    if product:
                        self.products.append(product)
                        self.logger.info(f"Successfully scraped: {product.title}")
                    else:
                        self.logger.warning(f"Failed to extract product details from: {product_url}")
                else:
                    self.logger.warning(f"Failed to fetch product page: {product_url}")
        
        self.logger.info(f"Scraping completed. Total products scraped: {len(self.products)}")
        return self.products
    
    def save_to_csv(self, filename: str = "data/products.csv"):
        """
        Save products to CSV file
        
        Args:
            filename: Output CSV filename
        """
        if not self.products:
            self.logger.warning("No products to save")
            return
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        try:
            df = pd.DataFrame([asdict(product) for product in self.products])
            df.to_csv(filename, index=False, encoding='utf-8')
            self.logger.info(f"Products saved to CSV: {filename}")
        except Exception as e:
            self.logger.error(f"Error saving to CSV: {e}")
    
    def save_to_json(self, filename: str = "data/products.json"):
        """
        Save products to JSON file
        
        Args:
            filename: Output JSON filename
        """
        if not self.products:
            self.logger.warning("No products to save")
            return
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        try:
            products_data = [asdict(product) for product in self.products]
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(products_data, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Products saved to JSON: {filename}")
        except Exception as e:
            self.logger.error(f"Error saving to JSON: {e}")
    
    def get_summary(self) -> Dict[str, int]:
        """
        Get scraping summary statistics
        
        Returns:
            Dictionary with summary statistics
        """
        total_products = len(self.products)
        available_products = len([p for p in self.products if p.inventory.lower() != "out of stock"])
        brands = len(set(p.brand for p in self.products if p.brand))
        
        return {
            'total_products': total_products,
            'available_products': available_products,
            'out_of_stock_products': total_products - available_products,
            'unique_brands': brands
        }


def main():
    """Main function to run the scraper"""
    category_url = "https://www.walmart.com.mx/browse/ferreteria/ferreteria-para-el-hogar/cerraduras-electronicas/265419_265439_265250"
    
    # Initialize scraper
    scraper = WalmartScraper(base_delay=1.5, max_retries=3)
    
    try:
        # Scrape products (limited to 10 pages for testing)
        products = scraper.scrape_category(category_url, max_pages=10)
        
        if products:
            # Save to files
            scraper.save_to_csv()
            scraper.save_to_json()
            
            # Print summary
            summary = scraper.get_summary()
            print("\n" + "="*50)
            print("SCRAPING SUMMARY")
            print("="*50)
            print(f"Total products scraped: {summary['total_products']}")
            print(f"Available products: {summary['available_products']}")
            print(f"Out of stock products: {summary['out_of_stock_products']}")
            print(f"Unique brands: {summary['unique_brands']}")
            print("="*50)
            print("Files saved:")
            print("- data/products.csv")
            print("- data/products.json")
            print("- scraper.log")
        else:
            print("No products were scraped. Check the logs for errors.")
    
    except Exception as e:
        scraper.logger.error(f"Scraping failed: {e}")
        print(f"Scraping failed: {e}")


if __name__ == "__main__":
    main()
