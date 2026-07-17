import os
import logging
import requests
from typing import List
from src.models.listing import PropertyListingDetail
from src.models.scores import FloodSafetyScore

logger = logging.getLogger(__name__)

# Core database of historically flood-prone districts/neighborhoods in Jakarta & Depok
HISTORICAL_FLOOD_ZONES = {
    "depok": [
        "sawangan baru", "pasir putih", "grogol", "beji", "pondok cina", 
        "situ pladen", "radar auri", "bukit cengkeh", "taman duta", "cilodong lowlands"
    ],
    "jakarta-selatan": [
        "kemang", "cipete", "pejaten", "pondok labu", "cilandak", "lenteng agung", 
        "petogogan", "rawajati", "kalibata", "mampang", "kuningan barat", "bintaro lowlands"
    ],
    "jakarta-timur": [
        "bidara cina", "kampung melayu", "cipinang", "cawang", "jatinegara", 
        "kramat jati", "ciracas", "cibubur", "pulogadung"
    ],
    "jakarta-barat": [
        "kembangan", "meruya", "kedoya", "cengkareng", "grogol petamburan", 
        "tanjung duren", "kalideres", "rawa buaya"
    ],
    "jakarta-utara": [
        "kelapa gading", "sunter", "penjaringan", "pluit", "pademangan", "marunda"
    ],
    "jakarta-pusat": [
        "kemayoran", "sawah besar", "tanah abang", "salemba", "petamburan", "cikini", "gambir"
    ],
    "bogor": [
        "cibinong lowlands", "bojonggede", "cilebut", "sukaraja", "bogor barat", "bogor utara", "dramaga"
    ],
    "bekasi": [
        "jatisampurna", "pondok gede", "rawalumbu", "bantar gebang", "bekasi timur", "bekasi barat", "bekasi utara", "tambun", "cibitung"
    ],
    "tangerang": [
        "ciputat", "pamulang", "pondok aren", "ciledug", "karawaci", "serpong lowlands", "bsd lowlands", "bintaro jaya lowlands"
    ]
}

class FloodRiskAgent:
    """
    Agent responsible for assessing flood risk based on local geographical databases, 
    waterway proximity checks (via Geoapify Places), and description text analysis.
    """

    def __init__(self):
        self.api_key = os.getenv("GEOAPIFY_API_KEY")
        logger.info("FloodRiskAgent initialized.")

    def check_nearby_waterways(self, lat: float, lon: float) -> bool:
        """
        Queries Geoapify Places API to check if any rivers, canals, or waterbodies are within 250 meters.
        """
        if not self.api_key:
            logger.warning("No Geoapify API key found. Skipping waterway proximity check.")
            return False

        # V2 Places API
        url = "https://api.geoapify.com/v2/places"
        params = {
            "categories": "natural.water",
            "filter": f"circle:{lon},{lat},250",
            "limit": 3,
            "apiKey": self.api_key
        }

        try:
            logger.info(f"Checking for nearby waterways within 250m of ({lat}, {lon})...")
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                features = data.get("features", [])
                if features:
                    waterway_names = []
                    for f in features:
                        name = f.get("properties", {}).get("name") or "Unnamed Waterway"
                        waterway_names.append(name)
                    logger.info(f"Waterways detected nearby: {waterway_names}")
                    return True
            else:
                logger.warning(f"Geoapify Places query returned status {response.status_code}")
        except Exception as e:
            logger.error(f"Error querying nearby waterways: {e}")
            
        return False

    def evaluate_flood_risk(self, listing: PropertyListingDetail) -> FloodSafetyScore:
        """
        Performs multi-factor flood risk evaluation.
        """
        logger.info(f"Evaluating flood safety for listing ID: {listing.id}")
        
        base_score = 8.0
        confidence = "Medium"
        risk_factors = []
        
        # 1. Text Analysis (Claims)
        desc_lower = (listing.description or "").lower()
        title_lower = (listing.title or "").lower()
        claims_flood_free = any(kw in desc_lower or kw in title_lower for kw in ["bebas banjir", "anti banjir", "tidak banjir", "aman banjir"])
        
        # 2. Regional Flood-Prone lookup
        location_lower = listing.location.lower()
        is_known_flood_zone = False
        matched_zone = ""
        
        for city, zones in HISTORICAL_FLOOD_ZONES.items():
            for zone in zones:
                if zone in location_lower or zone in desc_lower:
                    is_known_flood_zone = True
                    matched_zone = zone
                    break
            if is_known_flood_zone:
                break
                
        # 3. Waterway Proximity check
        waterway_detected = False
        if listing.latitude and listing.longitude:
            waterway_detected = self.check_nearby_waterways(listing.latitude, listing.longitude)
            
        # 4. Integrate Scoring Rules
        if waterway_detected:
            base_score -= 2.5
            risk_factors.append("Active waterway or canal detected within 250 meters of the property.")
            
        if is_known_flood_zone:
            base_score -= 5.0
            risk_factors.append(f"Located in historically flood-prone neighborhood/district zone: '{matched_zone.title()}'.")
            
        # Cross-reference claims with data
        if is_known_flood_zone:
            if claims_flood_free:
                confidence = "Low"
                base_score -= 0.5  # Suspicious claim penalty
                risk_factors.append("Warning: Agent claims property is 'Bebas Banjir', but area is historically flood-prone (potential marketing exaggeration).")
            else:
                confidence = "High"
                risk_factors.append("Note: No flood-free claims found for a historically flood-prone area.")
        else:
            if claims_flood_free:
                confidence = "High"
                base_score += 1.0  # Safe area and explicit agent claim
            else:
                confidence = "Medium"
                
        # Ensure scores reside strictly within [0.0, 10.0]
        final_score = max(0.0, min(10.0, base_score))
        
        logger.info(f"Flood risk evaluated: Score={final_score:.1f}, Confidence={confidence}, Risks count={len(risk_factors)}")
        
        return FloodSafetyScore(
            flood_score=round(final_score, 1),
            confidence=confidence,
            risk_factors=risk_factors
        )
