import os
import math
import time
import logging
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any, Tuple, Optional
from dotenv import load_dotenv
from src.models.listing import PropertyListingDetail, NearbyPlace

logger = logging.getLogger(__name__)
load_dotenv()

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Computes the great-circle distance between two points in meters using the Haversine formula.
    """
    R = 6371000.0  # Earth's radius in meters
    phi_1 = math.radians(lat1)
    phi_2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi_1) * math.cos(phi_2) *
         math.sin(delta_lambda / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c

class LocationPinpointerAgent:
    """
    Agent that uses geocoded POIs and distances to pinpoint exact listing coordinates via trilateration.
    Supports robust multi-tiered fallbacks to ensure every listing has coordinates.
    """

    def __init__(self):
        self.api_key = os.getenv("GEOAPIFY_API_KEY")
        if not self.api_key:
            logger.error("GEOAPIFY_API_KEY not found in environment variables. Please set it in your .env file.")
        else:
            logger.info("LocationPinpointerAgent initialized with Geoapify API key.")

    def geocode_place(self, name: str, proximity_lat: float, proximity_lon: float) -> Optional[Tuple[float, float]]:
        """
        Geocodes a landmark name using Geoapify API with proximity bias to retrieve (latitude, longitude).
        """
        if not self.api_key:
            logger.error("No API key available for geocoding.")
            return None

        # Clean search text
        search_text = f"{name}"
        
        # Build API URL with bias and filter to restrict results within 15km of the property's approximate location
        url = "https://api.geoapify.com/v1/geocode/search"
        params = {
            "text": search_text,
            "bias": f"proximity:{proximity_lon},{proximity_lat}",
            "filter": f"circle:{proximity_lon},{proximity_lat},15000",
            "limit": 1,
            "apiKey": self.api_key
        }

        try:
            logger.info(f"Geocoding POI: '{name}' near ({proximity_lat}, {proximity_lon})...")
            response = requests.get(url, params=params, timeout=10)
            if response.status_code != 200:
                logger.warning(f"Geoapify request failed with status {response.status_code}: {response.text}")
                return None

            data = response.json()
            features = data.get("features", [])
            if not features:
                logger.warning(f"No geocoding results found for POI '{name}'")
                return None

            # GeoJSON coordinates are [longitude, latitude]
            geom = features[0].get("geometry", {})
            coords = geom.get("coordinates", [])
            if len(coords) == 2:
                lon, lat = coords
                logger.info(f"Resolved '{name}' to ({lat}, {lon})")
                return lat, lon
            else:
                logger.warning(f"Unexpected coordinates structure for '{name}': {coords}")
                return None
        except Exception as e:
            logger.error(f"Error during geocoding of '{name}': {e}")
            return None

    def geocode_address_fallback(self, address: str) -> Optional[Tuple[float, float]]:
        """
        Geocodes a general address or sub-district text name (e.g. 'Margonda, Depok, Indonesia')
        without circular filters when base coordinates are missing.
        """
        if not self.api_key:
            return None

        url = "https://api.geoapify.com/v1/geocode/search"
        params = {
            "text": address,
            "limit": 1,
            "apiKey": self.api_key
        }

        try:
            logger.info(f"Attempting fallback geocoding for listing location text: '{address}'...")
            response = requests.get(url, params=params, timeout=10)
            if response.status_code != 200:
                logger.warning(f"Geoapify address fallback failed with status {response.status_code}")
                return None

            data = response.json()
            features = data.get("features", [])
            if features:
                geom = features[0].get("geometry", {})
                coords = geom.get("coordinates", [])
                if len(coords) == 2:
                    lon, lat = coords
                    logger.info(f"Resolved fallback address '{address}' to ({lat}, {lon})")
                    return lat, lon
        except Exception as e:
            logger.error(f"Error during fallback geocoding of '{address}': {e}")
        return None

    def calculate_trilateration_error(
        self,
        lat: float,
        lon: float,
        geocoded_pois: List[Tuple[Tuple[float, float], float]]
    ) -> float:
        """
        Calculates the sum of squared distance errors at coordinates (lat, lon)
        geocoded_pois: list of ((lat_i, lon_i), distance_meters)
        """
        total_error = 0.0
        for (poi_lat, poi_lon), target_dist in geocoded_pois:
            calc_dist = haversine_distance(lat, lon, poi_lat, poi_lon)
            total_error += (calc_dist - target_dist) ** 2
        return total_error

    def pinpoint_location(self, listing: PropertyListingDetail) -> Optional[Tuple[float, float]]:
        """
        Pins coordinates using:
        1. Trilateration from surrounding POIs (closest 5 landmarks)
        2. Web page approximate coordinate tags (base pin fallback)
        3. Text address geocoding (listing location query context)
        """
        # Tier 1: Try POI trilateration if base coordinate coordinates and POIs exist
        if listing.latitude and listing.longitude and abs(listing.latitude) > 0.01:
            valid_pois = [p for p in listing.nearby_places if p.distance_meters > 0][:5]
            if len(valid_pois) >= 2:
                geocoded_pois = []
                
                with ThreadPoolExecutor(max_workers=5) as executor:
                    future_to_poi = {
                        executor.submit(self.geocode_place, poi.name, listing.latitude, listing.longitude): poi 
                        for poi in valid_pois
                    }
                    
                    for future in as_completed(future_to_poi):
                        poi = future_to_poi[future]
                        try:
                            coords = future.result()
                            if coords:
                                poi_lat, poi_lon = coords
                                dist_from_listing = haversine_distance(listing.latitude, listing.longitude, poi_lat, poi_lon)
                                reported_dist = poi.distance_meters
                                
                                # Filter outliers (geocoded coordinates too far from listing, or distance mismatch)
                                if dist_from_listing > 5000:
                                    logger.warning(f"POI '{poi.name}' geocoded coords ({poi_lat:.6f}, {poi_lon:.6f}) are too far from approximate location ({listing.latitude:.6f}, {listing.longitude:.6f}) - {dist_from_listing:.1f}m. Skipping as outlier.")
                                    continue
                                if abs(dist_from_listing - reported_dist) > 2500:
                                    logger.warning(f"POI '{poi.name}' geocoded distance ({dist_from_listing:.1f}m) deviates too much from reported distance ({reported_dist:.1f}m). Skipping as outlier.")
                                    continue
                                    
                                geocoded_pois.append((coords, poi.distance_meters))
                        except Exception as e:
                            logger.error(f"Error during concurrent geocoding for POI '{poi.name}': {e}")

                if len(geocoded_pois) >= 2:
                    # Run Coordinate Descent / Hill Climbing
                    best_lat = listing.latitude
                    best_lon = listing.longitude
                    best_error = self.calculate_trilateration_error(best_lat, best_lon, geocoded_pois)

                    step_lat = 0.001
                    step_lon = 0.001
                    iterations = 0
                    min_step = 1e-7  # cm accuracy
                    
                    while step_lat > min_step or step_lon > min_step:
                        improved = False
                        neighbors = [
                            (best_lat + step_lat, best_lon),
                            (best_lat - step_lat, best_lon),
                            (best_lat, best_lon + step_lon),
                            (best_lat, best_lon - step_lon)
                        ]
                        
                        for next_lat, next_lon in neighbors:
                            err = self.calculate_trilateration_error(next_lat, next_lon, geocoded_pois)
                            if err < best_error:
                                best_lat = next_lat
                                best_lon = next_lon
                                best_error = err
                                improved = True
                                break
                                
                        if not improved:
                            step_lat *= 0.5
                            step_lon *= 0.5
                            
                        iterations += 1
                        if iterations > 1000:
                            break

                    offset_meters = haversine_distance(listing.latitude, listing.longitude, best_lat, best_lon)
                    logger.info(f"Trilateration pinpointed successfully. Lat: {best_lat:.6f}, Lng: {best_lon:.6f} (Shift: {offset_meters:.1f}m)")
                    return best_lat, best_lon

        # Tier 2: Fall back to direct base coordinates if they are valid
        if listing.latitude and listing.longitude and abs(listing.latitude) > 0.01:
            logger.info(f"Insufficient POIs for trilateration. Using base listing coordinates: ({listing.latitude}, {listing.longitude})")
            return listing.latitude, listing.longitude

        # Tier 3: Fall back to geocoding the listing's sub-district/city location string
        if listing.location:
            search_query = f"{listing.location}, Indonesia"
            coords = self.geocode_address_fallback(search_query)
            if coords:
                return coords

        logger.warning(f"Could not resolve any coordinates for listing ID: {listing.id}")
        return None
