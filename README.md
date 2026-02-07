# Shopify Product Scraper (Python + Playwright)

Production-ready Shopify product scraper built with Python + Playwright, designed for real-world eCommerce data extraction.

This scraper reliably collects product data from modern Shopify stores with dynamic rendering and CDN-hosted images.

## Features

- Scrapes real Shopify stores (tested on large production sites)
- Handles JavaScript-rendered pages via Playwright
- Extracts:
    - Product name
    - Price
    - Product URL
    - Main product image (Shopify CDN)
    - Availability (in stock / out of stock)
- Supports collections with pagination
- Outputs clean data to:
    - CSV
    - JSON
- Configuration-driven (config.py)
- Headless or visible browser mode
- Robust selectors for modern eCommerce layouts

## Reliability and Performance

- Uses DOM-based selectors and supports JSON-LD extraction logic
- Handles Shopify CDN image patterns including:
    - /cdn/shop/files/...
    - Fallback logic for src / srcset attributes
- Compatible with various Shopify URL structures:
    - /products/...
    - /collections/.../products/...
- Designed for low-maintenance and long-term stability

## Project Structure

shopify-scraper/
├── shopify_scraper.py     # Main scraper logic
├── config.py              # Configuration (store URL, limits, output)
├── requirements.txt       # Dependencies
├── output/                # Scraped results
│   ├── shopify_products.csv
│   └── shopify_products.json
├── README.md
└── .gitignore

## Configuration

Edit config.py before running to customize the target and behavior:

STORE_URL = "https://www.example-shopify-store.com"
MAX_PRODUCTS = 0      # 0 = unlimited
HEADLESS = True       # False = show browser
TIMEOUT = 30000       # ms

OUTPUT_CSV = "output/shopify_products.csv"
OUTPUT_JSON = "output/shopify_products.json"

## Installation and Usage

1. Install dependencies:
   pip install -r requirements.txt

2. Install Playwright browsers:
   playwright install chromium

3. Run the scraper:
   python shopify_scraper.py

## Sample Output

Data is structured in standard CSV or JSON formats with the following fields:

- product_name
- price
- product_url
- image_url
- availability

Example JSON record:
{
  "product_name": "Reynard Crew",
  "price": "$78.00",
  "product_url": "https://www.store.com/products/reynard-crew",
  "image_url": "https://www.store.com/cdn/shop/files/sample.jpg",
  "availability": "in stock"
}

## Use Cases

- Lead generation agencies
- Product catalog analysis
- Competitor price monitoring
- Market research
- Internal data pipelines
- Automation and reporting

## Notes

- This scraper is designed for publicly available data extraction.
- Respects store-specific robots.txt and common crawling etiquette.
- Optimized for client-owned or authorized targets.

## Author

Alex
Python Automation & Web Scraping Specialist
Upwork-ready delivery | Clean code | Production-tested