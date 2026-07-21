import sys
import time
import argparse
import logging
from src.database.db import initialize_database
from src.database.repository import is_listing_scraped, save_property_listing, get_all_properties
from src.scraper.scraper_agent import NineNineCoScraperAgent
from src.agents.location_pinpointer import LocationPinpointerAgent
from src.agents.environment_coordinator import EnvironmentCoordinator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

logger = logging.getLogger("IngestionPipeline")

def query_database_demo():
    """
    Queries and prints all stored listings and their environment ratings from the local database.
    """
    print("\n" + "=" * 60)
    print("        RETRIEVING PROPERTIES FROM LOCAL CACHE")
    print("=" * 60)
    
    properties = get_all_properties()
    
    if not properties:
        print("Database is currently empty. Run ingestion first!")
        print("=" * 60 + "\n")
        return
        
    print(f"Total listings cached in database: {len(properties)}")
    print("-" * 60)
    
    for idx, (detail, report) in enumerate(properties):
        print(f"\n[{idx+1}] {detail.title}")
        print(f"    ID:          {detail.id}")
        print(f"    Location:    {detail.location}")
        print(f"    Price:       {detail.price_formatted} ({detail.price_numeric} IDR)")
        print(f"    Coordinates: Lat {detail.latitude:.6f}, Lng {detail.longitude:.6f}" if detail.latitude else "    Coordinates: N/A")
        print(f"    Specs:       {detail.bedrooms} Bed | {detail.bathrooms} Bath | Land: {detail.land_size_m2}m2 | Building: {detail.building_size_m2}m2")
        print(f"    Certificate: {detail.certificate or 'N/A'}")
        print(f"    Scorecard:   Transit: {report.amenities.transit_score} | Health: {report.amenities.health_score} | Edu: {report.amenities.education_score} | Shop: {report.amenities.shopping_score}")
        print(f"    Flood Safe:  {report.safety.flood_score}/10 (Confidence: {report.safety.confidence})")
        print(f"    Overall Env: {report.overall_score}/10")
        print(f"    Verdict:     {report.verdict}")
        print("-" * 60)
        
    print("=" * 60 + "\n")

def run_ingestion(location: str, action: str, prop_type: str, limit: int):
    """
    Runs search scraping, filters duplicates, pinpoints locations, scores environment, 
    and saves to database.
    """
    logger.info(f"Starting ingestion for: {action} {prop_type} in {location} (Max fetch: {limit})")
    
    # Initialize agents
    pinpointer = LocationPinpointerAgent()
    coordinator = EnvironmentCoordinator()
    
    with NineNineCoScraperAgent(headless=False) as scraper:
        page = 1
        ingested_count = 0
        
        while ingested_count < limit:
            # 1. Fetch Search Listings
            logger.info(f"Fetching search listings from 99.co (Page {page})...")
            listings = scraper.search_listings(location=location, action=action, property_type=prop_type, page=page)
            
            if not listings:
                logger.warning(f"No listings found on search page {page}. Ending ingestion.")
                break
                
            logger.info(f"Found {len(listings)} listings on page {page}. Filtering duplicates and collecting details...")
            
            for listing in listings:
                if ingested_count >= limit:
                    logger.info(f"Target limit of {limit} reached. Stopping ingestion.")
                    break
                    
                # Check if already cached
                if is_listing_scraped(listing.id):
                    logger.info(f"Skipping listing ID {listing.id} (already cached in local database).")
                    continue
                    
                logger.info(f"Ingesting Listing ID {listing.id}: {listing.title}...")
                
                # 2. Get Detail specifications
                details = scraper.get_listing_details(listing)
                if not details:
                    logger.warning(f"Could not retrieve details for ID {listing.id}. Skipping.")
                    continue
                    
                # 3. Pinpoint Coordinates
                pinpointed_coords = pinpointer.pinpoint_location(details)
                if pinpointed_coords:
                    p_lat, p_lon = pinpointed_coords
                    details.latitude = p_lat
                    details.longitude = p_lon
                    
                # 4. Score surroundings
                report = coordinator.evaluate_environment(details)
                
                # 5. Save to SQLite DB
                save_property_listing(details, report)
                
                ingested_count += 1
                logger.info(f"Successfully cached ID {listing.id} | Overall Env Score: {report.overall_score}/10")
                
                # Sleep briefly between listing loops to prevent geocoder rate limits
                time.sleep(1.0)
                
            # Move to next page after finishing current page
            page += 1
            
        logger.info(f"Ingestion complete. Successfully cached {ingested_count} new listings in database.")

def main():
    parser = argparse.ArgumentParser(description="99.co Property Ingestion Pipeline")
    parser.add_argument("location", nargs="?", default="depok", help="Location query (e.g. depok)")
    parser.add_argument("--action", default="jual", choices=["jual", "sewa"], help="Action type (jual or sewa)")
    parser.add_argument("--type", default="rumah", help="Property type (rumah, apartemen, ruko, tanah)")
    parser.add_argument("--limit", type=int, default=5, help="Maximum number of listings to fetch and evaluate")
    parser.add_argument("--query-db", action="store_true", help="Print all listings currently stored in the local database")
    
    args = parser.parse_args()
    
    # Initialize DB Schema before execution
    initialize_database()
    
    if args.query_db:
        query_database_demo()
    else:
        run_ingestion(
            location=args.location,
            action=args.action,
            prop_type=args.type,
            limit=args.limit
        )

if __name__ == "__main__":
    main()
