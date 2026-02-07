"""
Shopify Product Scraper
Extracts product data from Shopify storefronts using Playwright
"""

import asyncio
import logging
import json
import csv
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
import config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ShopifyScraper:
    
    def __init__(self):
        self.products = []
        self.seen_urls = set()
    
    async def scrape(self):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=config.HEADLESS)
            page = await browser.new_page()
            
            try:
                collection_url = f"{config.STORE_URL}/collections/all"
                logger.info(f"Opening collection page: {collection_url}")
                
                await page.goto(collection_url, timeout=config.TIMEOUT)
                await page.wait_for_load_state("domcontentloaded")
                
                product_urls = await self._collect_product_urls(page)
                logger.info(f"Found {len(product_urls)} product URLs")
                
                for idx, url in enumerate(product_urls, 1):
                    if config.MAX_PRODUCTS > 0 and idx > config.MAX_PRODUCTS:
                        break
                    
                    logger.info(f"Scraping product {idx}/{len(product_urls)}: {url}")
                    product_data = await self._scrape_product(page, url)
                    
                    if product_data:
                        self.products.append(product_data)
                
                logger.info(f"Scraping completed. Total products: {len(self.products)}")
                
            except Exception as e:
                logger.error(f"Fatal error: {e}")
            finally:
                await browser.close()
        
        self._save_results()
    
    async def _collect_product_urls(self, page):
        product_urls = []
        scroll_attempts = 0
        max_scrolls = 10

        while scroll_attempts < max_scrolls:
            links = await page.locator('a[href*="/products/"]').all()

            for link in links:
                try:
                    href = await link.get_attribute('href')
                    if href and '/products/' in href:
                        full_url = href if href.startswith('http') else f"{config.STORE_URL}{href}"

                        if full_url not in self.seen_urls:
                            product_urls.append(full_url)
                            self.seen_urls.add(full_url)

                            if config.MAX_PRODUCTS > 0 and len(product_urls) >= config.MAX_PRODUCTS:
                                return product_urls
                except:
                    continue

            previous_count = len(product_urls)
            await page.mouse.wheel(0, 1000)
            await asyncio.sleep(1)
            scroll_attempts += 1

            links_after_scroll = await page.locator('a[href*="/products/"]').count()
            if links_after_scroll <= previous_count:
                break

        if len(product_urls) == 0:
            await page.goto(config.STORE_URL, timeout=config.TIMEOUT)
            await page.wait_for_load_state("domcontentloaded")

            for _ in range(3):
                await page.mouse.wheel(0, 1000)
                await asyncio.sleep(1)

            links = await page.locator('a[href*="/products/"]').all()
            for link in links:
                try:
                    href = await link.get_attribute('href')
                    if href and '/products/' in href:
                        full_url = href if href.startswith('http') else f"{config.STORE_URL}{href}"

                        if full_url not in self.seen_urls:
                            product_urls.append(full_url)
                            self.seen_urls.add(full_url)

                            if config.MAX_PRODUCTS > 0 and len(product_urls) >= config.MAX_PRODUCTS:
                                return product_urls
                except:
                    continue

        return product_urls
    
    async def _scrape_product(self, page, url):
        try:
            await page.goto(url, timeout=config.TIMEOUT)

            await page.wait_for_selector(
                "#pdp-product-title",
                state="visible",
                timeout=15000
            )

            product_data = {
                "product_url": url,
                "product_name": "",
                "price": "",
                "image_url": "",
                "availability": "out of stock"
            }

            # Extract product name
            try:
                title_element = await page.locator("#pdp-product-title").first.inner_text(timeout=3000)
                product_data["product_name"] = title_element.strip() if title_element else ""
            except:
                logger.warning(f"Title not found: {url}")

            # Extract price
            try:
                price_element = await page.locator("#product_price").first.inner_text(timeout=3000)
                product_data["price"] = price_element if price_element else ""
            except:
                logger.warning(f"Price not found: {url}")

            # Extract image
            try:
                img_src = None

                # Try selectors in order - check count BEFORE .first
                selectors = [
                    '#main-product img[src*="/cdn/shop/files/"]',
                    '#main-product img[src*="/cdn/shop/"]',
                    'img[fetchpriority="high"]',
                    'picture img[src*="/cdn/shop/"]',
                    'img[src*="/cdn/shop/"]'
                ]

                for selector in selectors:
                    try:
                        locator = page.locator(selector)
                        # Check count on locator BEFORE calling .first
                        if await locator.count() > 0:
                            img_element = locator.first
                            img_src = await img_element.get_attribute("src")

                            # Fallback to srcset if src is empty
                            if not img_src:
                                srcset = await img_element.get_attribute("srcset")
                                if srcset:
                                    # Take first URL before comma
                                    img_src = srcset.split(',')[0].strip().split()[0]

                            if img_src:
                                break
                    except:
                        continue

                # Normalize URL to absolute https://
                if img_src:
                    img_src = img_src.strip()
                    if img_src.startswith('//'):
                        product_data["image_url"] = f"https:{img_src}"
                    elif img_src.startswith('http://'):
                        product_data["image_url"] = img_src.replace('http://', 'https://', 1)
                    elif img_src.startswith('https://'):
                        product_data["image_url"] = img_src
                    elif img_src.startswith('/'):
                        product_data["image_url"] = f"{config.STORE_URL}{img_src}"
                    else:
                        product_data["image_url"] = img_src

                if not product_data["image_url"]:
                    logger.warning(f"Image not found: {url}")

            except Exception as e:
                logger.warning(f"Image not found: {url}")

            # Extract availability
            try:
                add_to_cart_button = await page.locator('button[name="add"], [type="submit"]').first.is_visible(timeout=3000)
                if add_to_cart_button:
                    button_text = await page.locator('button[name="add"], [type="submit"]').first.text_content()
                    if button_text and "sold out" not in button_text.lower():
                        product_data["availability"] = "in stock"
            except:
                pass

            return product_data

        except PlaywrightTimeout:
            logger.error(f"Timeout loading {url}")
            return None
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return None
    
    def _save_results(self):
        if not self.products:
            logger.warning("No products to save")
            return
        
        # Save CSV
        with open(config.OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=["product_name", "price", "product_url", "image_url", "availability"])
            writer.writeheader()
            writer.writerows(self.products)
        logger.info(f"Saved CSV: {config.OUTPUT_CSV}")
        
        # Save JSON
        with open(config.OUTPUT_JSON, 'w', encoding='utf-8') as f:
            json.dump(self.products, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved JSON: {config.OUTPUT_JSON}")


if __name__ == "__main__":
    scraper = ShopifyScraper()
    asyncio.run(scraper.scrape())