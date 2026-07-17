import re
import logging
from typing import List, Optional, Union
from playwright.sync_api import sync_playwright
from src.scraper.client import fetch_page_data
from src.scraper.parser import parse_listings_from_json, parse_listing_detail, parse_listing_summary
from src.models.listing import PropertyListingSummary, PropertyListingDetail

logger = logging.getLogger(__name__)

class NineNineCoScraperAgent:
    """
    99.co Scraper Agent coordinating browsing, extraction, and validation of property listings on 99.co/id.
    """
    
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        logger.info(f"Initializing 99.co Scraper Agent (headless={headless})")

    def __enter__(self):
        self.start_session()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def start_session(self):
        if not self.context:
            logger.info("Starting persistent Playwright session on Scraper Agent...")
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(
                headless=self.headless,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-sandbox",
                    "--disable-dev-shm-usage"
                ]
            )
            self.context = self.browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                viewport={"width": 1280, "height": 800},
                locale="id-ID",
                timezone_id="Asia/Jakarta",
                extra_http_headers={
                    "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
                    "Referer": "https://www.99.co/"
                }
            )

    def close(self):
        logger.info("Closing Scraper Agent Playwright session...")
        if self.context:
            try:
                self.context.close()
            except Exception as e:
                logger.error(f"Error closing Playwright context: {e}")
            self.context = None
        if self.browser:
            try:
                self.browser.close()
            except Exception as e:
                logger.error(f"Error closing Playwright browser: {e}")
            self.browser = None
        if self.playwright:
            try:
                self.playwright.stop()
            except Exception as e:
                logger.error(f"Error stopping Playwright: {e}")
            self.playwright = None

    def _ensure_session(self):
        if not self.context:
            self.start_session()

    def build_search_url(
        self,
        location: str = "indonesia",
        action: str = "jual",
        property_type: str = "rumah",
        page: int = 1
    ) -> str:
        """
        Constructs a 99.co search URL based on location, action, and property type.
        E.g. https://www.99.co/id/jual/rumah/depok/?page=2
        """
        action = action.lower().strip()
        location = location.lower().strip().replace(" ", "-")
        property_type = property_type.lower().strip()
        
        # Format action (jual/sewa)
        if action not in ["jual", "sewa"]:
            logger.warning(f"Invalid action '{action}' specified. Defaulting to 'jual'.")
            action = "jual"
            
        # Format property type
        if property_type not in ["rumah", "apartemen", "tanah", "ruko", "kos", "gudang", "ruang-usaha"]:
            logger.warning(f"Property type '{property_type}' might be non-standard.")
            
        # If location is 'indonesia', 'all', or empty
        if location in ["indonesia", "all", "semua", ""]:
            # 99.co uses the property type directly as a slug or leaves it
            url = f"https://www.99.co/id/{action}/{property_type}/"
        else:
            url = f"https://www.99.co/id/{action}/{property_type}/{location}/"
            
        # Append page query parameter
        if page > 1:
            url += f"?page={page}"
            
        return url

    def search_listings(
        self,
        location: str = "indonesia",
        action: str = "jual",
        property_type: str = "rumah",
        page: int = 1
    ) -> List[PropertyListingSummary]:
        """
        Scrapes a search result page on 99.co and returns a list of PropertyListingSummary objects.
        """
        url = self.build_search_url(location, action, property_type, page)
        logger.info(f"Scraping search listings from URL: {url}")
        
        # We wait for the __NEXT_DATA__ script tag to be attached
        self._ensure_session()
        page_data = fetch_page_data(url, wait_selector="script#__NEXT_DATA__", headless=self.headless, browser_context=self.context)
        
        if not page_data.get("next_data"):
            logger.error("Failed to extract page data for search listings.")
            return []
            
        listings = parse_listings_from_json(page_data["next_data"])
        logger.info(f"Successfully scraped {len(listings)} listings from page {page}")
        return listings

    def get_listing_details(
        self,
        listing_input: Union[str, PropertyListingSummary]
    ) -> Optional[PropertyListingDetail]:
        """
        Scrapes a detailed listing page on 99.co and returns a PropertyListingDetail object.
        Accepts either a full detail URL string or an existing PropertyListingSummary object.
        """
        if isinstance(listing_input, PropertyListingSummary):
            url = listing_input.url
            summary = listing_input
        else:
            url = listing_input
            # If only a URL is provided, we build a stub summary to inherit from
            # e.g., https://www.99.co/id/properti/rumah-dijual-590jt-cilodong-cp-1014116066
            listing_id = "unknown"
            match = re.search(r'-cp-(\d+)', url)
            if match:
                listing_id = match.group(1)
            else:
                parts = [p for p in url.split("/") if p]
                if parts:
                    listing_id = parts[-1].split("?")[0]
                    
            summary = PropertyListingSummary(
                id=listing_id,
                title="Stub Title",
                price_formatted="Rp 0",
                location="Unknown Location",
                property_type="rumah",
                url=url
            )
            
        logger.info(f"Scraping listing details from URL: {url}")
        self._ensure_session()
        page_data = fetch_page_data(url, wait_selector="script#__NEXT_DATA__", headless=self.headless, browser_context=self.context)
        
        if not page_data.get("next_data"):
            logger.error(f"Failed to extract details from URL: {url}")
            return None
            
        # Parse and augment summary with details
        details = parse_listing_detail(page_data["next_data"], summary)
        
        # If we had a stub summary, we try to reconstruct missing fields from the detail data if they exist
        if isinstance(listing_input, str):
            page_props = page_data["next_data"].get("props", {}).get("pageProps", {})
            property_details = page_props.get("data", {})
            if property_details:
                parsed_stub = parse_listing_summary(property_details)
                if parsed_stub:
                    # Merge parsed stub fields
                    details.title = parsed_stub.title if parsed_stub.title != "No Title" else details.title
                    details.price_formatted = parsed_stub.price_formatted if parsed_stub.price_formatted != "Rp 0" else details.price_formatted
                    details.price_numeric = parsed_stub.price_numeric or details.price_numeric
                    details.location = parsed_stub.location if parsed_stub.location != "Unknown Location" else details.location
                    details.property_type = parsed_stub.property_type
                    details.land_size_m2 = parsed_stub.land_size_m2 or details.land_size_m2
                    details.building_size_m2 = parsed_stub.building_size_m2 or details.building_size_m2
                    details.bedrooms = parsed_stub.bedrooms or details.bedrooms
                    details.bathrooms = parsed_stub.bathrooms or details.bathrooms
                    details.agent_name = parsed_stub.agent_name or details.agent_name
                    details.agency_name = parsed_stub.agency_name or details.agency_name
                    
        logger.info(f"Successfully scraped details for listing ID: {details.id}")
        return details
