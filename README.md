# Walmart Product Scraper

A production-ready Python web scraper for collecting product data from Walmart Mexico's electronic locks category.

## 🎯 Overview

This scraper collects comprehensive product information from the Walmart Mexico electronic locks category, including SKU, model, price, inventory status, URL, title, and brand for every product across all pages.

**Target Category:** https://www.walmart.com.mx/browse/ferreteria/ferreteria-para-el-hogar/cerraduras-electronicas/265419_265439_265250

## 🧩 Features

- **Complete Data Collection**: Extracts SKU, Model, Price, Inventory, URL, Title, and Brand
- **Pagination Support**: Automatically navigates through all pages
- **Polite Scraping**: Randomized delays and user agent rotation
- **Retry Logic**: Robust error handling with exponential backoff
- **Multiple Output Formats**: CSV and JSON export
- **Comprehensive Logging**: Detailed logs for monitoring and debugging
- **Unit Tests**: Test coverage for core parsing functions
- **Clean Architecture**: Modular design following Clean Code principles

## 📁 Project Structure

```
WalmartProductScraper/
├── src/
│   ├── scraper.py              # Main scraper class
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── file_utils.py       # File operations utilities
│   │   └── config.py           # Configuration management
│   └── parsers/
│       ├── __init__.py
│       ├── product_parser.py   # Product data extraction
│       └── pagination_parser.py # Pagination handling
├── tests/
│   ├── __init__.py
│   ├── test_parsers.py         # Parser unit tests
│   └── test_scraper.py         # Scraper unit tests
├── data/                       # Output directory (created automatically)
├── requirements.txt            # Python dependencies
└── README.md                  # This file
```

## 🚀 Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package installer)

### Setup

1. **Clone or download the project:**
   ```bash
   git clone <repository-url>
   cd WalmartProductScraper
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## 🔧 Usage

### Basic Usage

Run the scraper with default settings:

```bash
python src/scraper.py
```

### Programmatic Usage

```python
from src.scraper import WalmartScraper

# Initialize scraper
scraper = WalmartScraper(base_delay=1.5, max_retries=3)

# Scrape products (limited to 10 pages for testing)
category_url = "https://www.walmart.com.mx/browse/ferreteria/ferreteria-para-el-hogar/cerraduras-electronicas/265419_265439_265250"
products = scraper.scrape_category(category_url, max_pages=10)

# Save results
scraper.save_to_csv("data/products.csv")
scraper.save_to_json("data/products.json")

# Get summary
summary = scraper.get_summary()
print(f"Scraped {summary['total_products']} products")
```

### Configuration

You can customize the scraper behavior by modifying the `WalmartScraper` initialization:

```python
scraper = WalmartScraper(
    base_delay=2.0,      # Base delay between requests (seconds)
    max_retries=5        # Maximum retry attempts for failed requests
)
```

### Environment Variables

You can also configure the scraper using environment variables:

```bash
export WALMART_SCRAPER_BASE_DELAY=2.0
export WALMART_SCRAPER_MAX_RETRIES=5
export WALMART_SCRAPER_OUTPUT_DIR=./output
export WALMART_SCRAPER_LOG_LEVEL=INFO
```

## 📊 Output Files

The scraper generates the following output files:

### 1. `data/products.csv`
CSV file containing all scraped products with the following columns:
- `sku`: Product SKU/identifier
- `model`: Product model number
- `price`: Product price
- `inventory`: Inventory status (Available/Out of Stock)
- `url`: Product URL
- `title`: Product title
- `brand`: Product brand

### 2. `data/products.json`
JSON file with the same data in structured format for programmatic use.

### 3. `scraper.log`
Detailed log file containing:
- Request/response information
- Error messages and retry attempts
- Scraping progress updates
- Summary statistics

## 🧪 Testing

Run the unit tests to verify the scraper functionality:

```bash
# Run all tests
pytest tests/

# Run with coverage report
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_parsers.py
```

## 📈 Approach Used for Data Collection

The scraper uses a **requests + BeautifulSoup-based approach** that:

1. **Loads category pages** systematically, starting from page 1
2. **Extracts product links** using multiple CSS selector strategies
3. **Collects product details** from individual product pages
4. **Handles pagination** automatically by detecting total page count
5. **Implements caching and delay mechanisms** to reduce server load
6. **Exports results** to both CSV and JSON formats automatically

### Key Technical Features:

- **Multiple Selector Strategies**: Uses various CSS selectors to handle different page layouts
- **Robust Error Handling**: Implements retry logic with exponential backoff
- **Polite Scraping**: Random delays and user agent rotation to avoid rate limiting
- **Comprehensive Logging**: Tracks all operations for debugging and monitoring
- **Modular Design**: Separates parsing, fetching, and data export logic

## ⚙️ Technical Details

### Dependencies

- **requests**: HTTP library for making web requests
- **beautifulsoup4**: HTML parsing library
- **pandas**: Data manipulation and CSV export
- **lxml**: Fast XML/HTML parser
- **fake-useragent**: User agent rotation
- **pytest**: Testing framework

### Performance Considerations

- **Delay Management**: Configurable delays between requests (default: 1.5s + randomization)
- **Retry Logic**: Up to 3 retry attempts with exponential backoff
- **Memory Efficient**: Processes products individually to minimize memory usage
- **Bandwidth Optimization**: Only requests necessary pages and content

### Error Handling

- **Network Errors**: Automatic retry with exponential backoff
- **Parsing Errors**: Graceful handling of missing or malformed data
- **Rate Limiting**: Respectful delays and user agent rotation
- **Logging**: Comprehensive error logging for debugging

## 📋 Scheduled Runs

For automatic/scheduled runs, you can use:

### Using Python's `schedule` library:

```python
import schedule
import time
from src.scraper import WalmartScraper

def run_scraper():
    scraper = WalmartScraper()
    scraper.scrape_category(category_url)
    scraper.save_to_csv()
    scraper.save_to_json()

# Schedule to run daily at 2 AM
schedule.every().day.at("02:00").do(run_scraper)

while True:
    schedule.run_pending()
    time.sleep(60)
```

### Using cron (Linux/macOS):

```bash
# Add to crontab (runs daily at 2 AM)
0 2 * * * cd /path/to/WalmartProductScraper && python src/scraper.py
```

### Using Windows Task Scheduler:

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., daily at 2 AM)
4. Set action to run: `python src/scraper.py`
5. Set start in directory to project path

## 🔍 Monitoring and Debugging

### Log Analysis

Check the `scraper.log` file for detailed information about:
- Request success/failure rates
- Retry attempts and reasons
- Product extraction statistics
- Performance metrics

### Common Issues

1. **Rate Limiting**: Increase `base_delay` if getting blocked
2. **Missing Products**: Check if selectors need updating due to site changes
3. **Network Errors**: Verify internet connection and site availability

## 📝 License

This project is provided as-is for educational and research purposes. Please ensure compliance with Walmart's robots.txt and terms of service when using this scraper.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📞 Support

For issues or questions:
1. Check the logs in `scraper.log`
2. Run the unit tests to verify functionality
3. Review the error messages and adjust configuration as needed

---

**Note**: This scraper is designed to be respectful of the target website. It includes delays, retry logic, and user agent rotation to minimize server load. Please use responsibly and in accordance with the website's terms of service.
