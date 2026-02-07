"""
Configuration file for Shopify Product Scraper

Only configuration lives here.
No scraping logic should be added to this file.
"""

import os

# ============================================================
# PROJECT PATHS
# ============================================================

# Absolute path of project root (where config.py is located)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Output directory (for CSV / JSON)
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# TARGET STORE
# ============================================================

STORE_URL = "https://www.tentree.com"
COLLECTION_URL = f"{STORE_URL}/collections/all"

# ============================================================
# SCRAPING LIMITS
# ============================================================

# Maximum number of products to scrape
# Set to 0 for unlimited
MAX_PRODUCTS = 20

# ============================================================
# BROWSER SETTINGS
# ============================================================

# Set to False if you want to see the browser (debugging)
HEADLESS = True

# Page load timeout (milliseconds)
TIMEOUT = 30_000

# ============================================================
# OUTPUT FILES
# ============================================================

OUTPUT_CSV = os.path.join(OUTPUT_DIR, "shopify_products.csv")
OUTPUT_JSON = os.path.join(OUTPUT_DIR, "shopify_products.json")

# ============================================================
# LOGGING
# ============================================================

LOG_LEVEL = "INFO"
