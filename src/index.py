import sys
import logging
from src.scraper.scraper_agent import NineNineCoScraperAgent
from src.agents.location_pinpointer import LocationPinpointerAgent, haversine_distance
from src.agents.environment_coordinator import EnvironmentCoordinator

# Setup logging to print clean messages to console
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

def main():
    print("=" * 60)
    print("        99.CO SCRAPER & ENVIRONMENT MULTI-AGENT PIPELINE")
    print("=" * 60)
    
    # 1. Scraper Node
    agent = NineNineCoScraperAgent(headless=False)
    try:
        # Test query: Jual Rumah in Bogor
        location = "bogor"
        action = "jual"
        prop_type = "rumah"
        
        print(f"\n1. Searching for listings: {action} {prop_type} in {location}...")
        listings = agent.search_listings(location=location, action=action, property_type=prop_type, page=1)
        
        if not listings:
            print("\n[WARNING] No listings found or scraping was blocked/failed.")
            return
            
        print(f"\nFound {len(listings)} listings! Displaying the first 10:")
        for i, item in enumerate(listings[:10]):
            print(f"\n[{i+1}] {item.title}")
            print(f"    ID: {item.id}")
            print(f"    Price: {item.price_formatted} ({item.price_numeric} IDR)")
            print(f"    Location: {item.location}")
            print(f"    Specs: {item.bedrooms} Bed | {item.bathrooms} Bath | Land: {item.land_size_m2}m2 | Building: {item.building_size_m2}m2")
            print(f"    URL: {item.url}")
            
        # Loop over the first 10 listings and fetch details
        limit_targets = listings[:10]
        for idx_target, target in enumerate(limit_targets):
            print(f"\n" + "=" * 60)
            print(f" PROCESSING LISTING {idx_target+1}/{len(limit_targets)}: {target.title} (ID: {target.id})")
            print(f"=" * 60)
            
            print(f"\n2. Fetching deep details for: {target.title} (ID: {target.id})...")
            details = agent.get_listing_details(target)
            
            if not details:
                print(f"\n[ERROR] Failed to fetch listing details for ID {target.id}. Skipping.")
                continue
                
            print("\nListing Details Extracted Successfully!")
            print("-" * 60)
            print(f"Title:       {details.title}")
            print(f"Location:    {details.location}")
            print(f"Price:       {details.price_formatted} ({details.price_numeric} IDR)")
            print(f"Certificate: {details.certificate or 'N/A'}")
            print(f"Electricity: {details.electricity_watts} W" if details.electricity_watts else "Electricity: N/A")
            print(f"Carports:    {details.carports or 'N/A'}")
            print(f"Floors:      {details.floors or 'N/A'}")
            print(f"Furnishing:  {details.furnishing or 'N/A'}")
            print(f"Approx Pin:  Lat {details.latitude}, Lng {details.longitude}" if details.latitude else "Approx Pin:  N/A")
            print(f"Images count: {len(details.images)}")
            
            print("\nNearby Places (Top 5):")
            if details.nearby_places:
                for idx, poi in enumerate(details.nearby_places[:5]):
                    print(f"  - {poi.name} ({poi.category}) - {poi.distance_meters:.0f} meters")
            else:
                print("  None found.")
                
            print(f"\nDescription (first 200 chars):\n{details.description[:200] if details.description else 'N/A'}...")
            print("-" * 60)
            
            # 2. Pinpoint Location using Geocoded Trilateration
            p_lat, p_lon = None, None
            if details.latitude and details.longitude and details.nearby_places:
                print("\n3. Pinpointing exact coordinates using geocoded POIs and distances...")
                pinpointer = LocationPinpointerAgent()
                pinpointed_coords = pinpointer.pinpoint_location(details)
                
                if pinpointed_coords:
                    p_lat, p_lon = pinpointed_coords
                    offset = haversine_distance(details.latitude, details.longitude, p_lat, p_lon)
                    print("\n" + "=" * 60)
                    print("        PINPOINTER RESULT SUMMARY")
                    print("=" * 60)
                    print(f"Approx Listing Pin:   Lat {details.latitude:.6f}, Lng {details.longitude:.6f}")
                    print(f"Resolved Coordinates: Lat {p_lat:.6f}, Lng {p_lon:.6f}")
                    print(f"Estimated Offset:     {offset:.1f} meters")
                    print("=" * 60 + "\n")
                    
                    # Update coordinate pins to exact ones for environment scoring
                    details.latitude = p_lat
                    details.longitude = p_lon
                else:
                    print("\n[WARNING] Trilateration calculation failed. Keeping approximate pin.")
            else:
                print("\n[WARNING] Missing location data or POIs; cannot calculate exact coordinates.")

            # 3. Score Environment Quality
            print("\n4. Running Environment Coordinator Agent pipeline...")
            coordinator = EnvironmentCoordinator()
            report = coordinator.evaluate_environment(details)
            
            print("\n" + "=" * 60)
            print("        ENVIRONMENT PIPELINE ANALYSIS REPORT")
            print("=" * 60)
            print(f"Target Listing: {details.title}")
            print(f"Final Resolved Coordinates: {details.latitude:.6f}, {details.longitude:.6f}" if details.latitude else "Coordinates: N/A")
            print("-" * 60)
            print("1. PUBLIC AMENITIES SCORECARD (0-10):")
            print(f"  - Public Transit Accessibility:   {report.amenities.transit_score}/10")
            print(f"  - Healthcare & Medical Care:      {report.amenities.health_score}/10")
            print(f"  - Education & Nearby Schools:     {report.amenities.education_score}/10")
            print(f"  - Daily Shopping Convenience:     {report.amenities.shopping_score}/10")
            print("-" * 60)
            print("2. SAFETY & FLOOD RISK CARD (0-10):")
            print(f"  - Flood Safety Rating:            {report.safety.flood_score}/10 (Higher is safer)")
            print(f"  - Assessment Confidence:          {report.safety.confidence}")
            if report.safety.risk_factors:
                print("  - Identified Safety Factors:")
                for factor in report.safety.risk_factors:
                    print(f"    * {factor}")
            else:
                print("  - Identified Safety Factors: None (Clean environment)")
            print("-" * 60)
            print(f"OVERALL ENVIRONMENT SCORE:           {report.overall_score}/10")
            print(f"SUMMARY VERDICT:                     {report.verdict}")
            print("=" * 60 + "\n")
            
            # Sleep briefly to not slam the geocoding APIs and avoid rate limiting
            import time
            time.sleep(1.0)
    finally:
        agent.close()

if __name__ == "__main__":
    main()
