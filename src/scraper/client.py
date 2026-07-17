import json
import logging
from typing import Dict, Any, Optional
from playwright.sync_api import sync_playwright

logger = logging.getLogger(__name__)

def fetch_page_data(
    url: str,
    wait_selector: Optional[str] = None,
    timeout_ms: int = 30000,
    headless: bool = False,
    browser_context: Optional[Any] = None
) -> Dict[str, Any]:
    """
    Launches a browser (defaults to headful mode to pass Cloudflare Turnstile),
    navigates to the URL, and returns:
    {
       "html": str (the page HTML content),
       "next_data": Optional[Dict] (the parsed __NEXT_DATA__ JSON if found)
    }
    """
    logger.info(f"Navigating to {url} (headless={headless})")
    result = {
        "html": "",
        "next_data": None
    }
    
    if browser_context:
        page = browser_context.new_page()
        page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        try:
            _fetch_with_page(page, url, wait_selector, timeout_ms, headless, result)
        except Exception as e:
            logger.error(f"Error fetching data from {url} with shared context: {e}")
        finally:
            page.close()
        return result

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage"
            ]
        )
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800},
            locale="id-ID",
            timezone_id="Asia/Jakarta",
            extra_http_headers={
                "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
                "Referer": "https://www.99.co/"
            }
        )
        
        page = context.new_page()
        page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        try:
            _fetch_with_page(page, url, wait_selector, timeout_ms, headless, result)
        except Exception as e:
            logger.error(f"Error fetching data from {url}: {e}")
        finally:
            context.close()
            browser.close()
            
    return result

def _fetch_with_page(page, url, wait_selector, timeout_ms, headless, result):
    # We wait for domcontentloaded to avoid waiting forever for secondary analytics scripts
    response = page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
    if response and response.status != 200:
        logger.warning(f"Request to {url} returned status code {response.status}")
        
    # If we are in headful mode, wait brief moments for Turnstile verification to finish
    if not headless:
        # Sleep briefly to ensure cloudflare challenges complete navigation
        page.wait_for_timeout(3000)
        
    # Wait for specific selector if requested
    if wait_selector:
        try:
            state = "attached" if "script" in wait_selector else "visible"
            page.wait_for_selector(wait_selector, state=state, timeout=5000)
        except Exception as e:
            logger.warning(f"Timeout waiting for selector {wait_selector}: {e}")
            
    # Extract HTML content
    html_content = page.content()
    result["html"] = html_content
    
    # Locate script#__NEXT_DATA__
    next_data_script = page.locator("script#__NEXT_DATA__")
    if next_data_script.count() > 0:
        json_content = next_data_script.first.inner_text()
        try:
            result["next_data"] = json.loads(json_content)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode __NEXT_DATA__ JSON: {e}")
