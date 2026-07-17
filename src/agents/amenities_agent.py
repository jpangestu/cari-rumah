import logging
from src.models.listing import PropertyListingDetail
from src.models.scores import AmenitiesScores

logger = logging.getLogger(__name__)

def interpolate_score(distance: float, points: list) -> float:
    """
    Interpolates a score from distance using list of (distance_threshold, score) points.
    points must be sorted by distance.
    """
    if not points:
        return 2.0
    if distance <= points[0][0]:
        return points[0][1]
    if distance >= points[-1][0]:
        return points[-1][1]
        
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i+1]
        if x1 <= distance <= x2:
            return y1 + (y2 - y1) * (distance - x1) / (x2 - x1)
            
    return points[-1][1]

class AmenitiesAgent:
    """
    Agent responsible for evaluating the accessibility and quality of public amenities 
    (Transit, Health, Education, Shopping) near a listing.
    """

    def __init__(self):
        logger.info("AmenitiesAgent initialized.")

    def evaluate_amenities(self, listing: PropertyListingDetail) -> AmenitiesScores:
        """
        Processes listing POIs and computes scores from 0 to 10 for key amenities.
        """
        logger.info(f"Evaluating amenities scorecard for listing ID: {listing.id}")
        
        transit_pois = []
        health_pois = []
        education_pois = []
        shopping_pois = []
        
        # Categorize nearby places
        for poi in listing.nearby_places:
            name_lower = poi.name.lower().strip()
            cat_lower = poi.category.lower().strip()
            
            # 1. Public Transit Match
            if (
                cat_lower in ["transportasi", "transit"] or
                any(kw in name_lower for kw in ["stasiun", "terminal", "halte", "gerbang tol", "krl", "mrt", "lrt"])
            ):
                transit_pois.append(poi)
                
            # 2. Healthcare Match
            if (
                cat_lower in ["kesehatan", "health", "hospital"] or
                any(kw in name_lower for kw in ["rs", "rumah sakit", "klinik", "puskesmas", "apotek", "medical"])
            ):
                health_pois.append(poi)
                
            # 3. Education Match
            if (
                cat_lower in ["sekolah", "pendidikan", "school", "education"] or
                any(kw in name_lower for kw in ["sd", "smp", "sma", "sekolah", "stkip", "universitas", "kampus", "taud", "tk", "paud"])
            ):
                education_pois.append(poi)
                
            # 4. Shopping / Grocery Match
            if (
                cat_lower in ["belanja", "shopping", "pasar", "supermarket"] or
                any(kw in name_lower for kw in ["mall", "pasar", "superindo", "minimarket", "alfamart", "indomaret", "lotte", "hypermart", "plaza", "grand"])
            ):
                shopping_pois.append(poi)

        # ----------------------------------------------------
        # 1. TRANSIT SCORE CALCULATION
        # ----------------------------------------------------
        if not transit_pois:
            transit_score = 2.0
        else:
            min_transit_dist = min(p.distance_meters for p in transit_pois)
            transit_points = [(0.0, 10.0), (1000.0, 10.0), (2000.0, 8.0), (3000.0, 6.0), (5000.0, 4.0), (10000.0, 2.0)]
            transit_score = interpolate_score(min_transit_dist, transit_points)
        
        # ----------------------------------------------------
        # 2. HEALTHCARE SCORE CALCULATION
        # ----------------------------------------------------
        if not health_pois:
            health_score = 2.0
        else:
            min_health_dist = min(p.distance_meters for p in health_pois)
            health_points = [(0.0, 10.0), (1500.0, 10.0), (3000.0, 8.0), (5000.0, 5.0), (10000.0, 2.0)]
            health_score = interpolate_score(min_health_dist, health_points)

        # ----------------------------------------------------
        # 3. SHOPPING SCORE CALCULATION
        # ----------------------------------------------------
        if not shopping_pois:
            shopping_score = 2.0
        else:
            min_shop_dist = min(p.distance_meters for p in shopping_pois)
            shop_points = [(0.0, 10.0), (1000.0, 10.0), (2500.0, 8.0), (5000.0, 5.0), (10000.0, 2.0)]
            shopping_score = interpolate_score(min_shop_dist, shop_points)

        # ----------------------------------------------------
        # 4. EDUCATION SCORE CALCULATION (Proximity + Density)
        # ----------------------------------------------------
        if not education_pois:
            education_score = 2.0
        else:
            # Proximity
            min_edu_dist = min(p.distance_meters for p in education_pois)
            edu_points = [(0.0, 10.0), (1000.0, 10.0), (2000.0, 8.0), (3000.0, 6.0), (6000.0, 2.0)]
            proximity_score = interpolate_score(min_edu_dist, edu_points)
                
            # Density (choices within 3km)
            edu_in_3km = len([p for p in education_pois if p.distance_meters <= 3000])
            if edu_in_3km >= 3:
                density_score = 10.0
            elif edu_in_3km == 2:
                density_score = 7.0
            elif edu_in_3km == 1:
                density_score = 4.0
            else:
                density_score = 0.0
                
            education_score = (proximity_score * 0.6) + (density_score * 0.4)

        logger.info(
            f"Amenities scores evaluated: Transit={transit_score:.1f}, Health={health_score:.1f}, "
            f"Edu={education_score:.1f}, Shopping={shopping_score:.1f}"
        )
        
        return AmenitiesScores(
            transit_score=round(transit_score, 1),
            education_score=round(education_score, 1),
            health_score=round(health_score, 1),
            shopping_score=round(shopping_score, 1)
        )
