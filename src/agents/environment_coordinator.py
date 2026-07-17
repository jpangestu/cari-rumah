import logging
from src.models.listing import PropertyListingDetail
from src.models.scores import EnvironmentReport
from src.agents.amenities_agent import AmenitiesAgent
from src.agents.flood_agent import FloodRiskAgent
from src.agents.legal_agent import LegalAgent

logger = logging.getLogger(__name__)

class EnvironmentCoordinator:
    """
    Orchestrator Agent that delegates tasks to AmenitiesAgent, FloodRiskAgent, and LegalAgent,
    consolidates their scorecards, and calculates a weighted overall environment score.
    """

    def __init__(self):
        self.amenities_agent = AmenitiesAgent()
        self.flood_agent = FloodRiskAgent()
        self.legal_agent = LegalAgent()
        logger.info("EnvironmentCoordinator initialized with LegalAgent.")

    def evaluate_environment(self, listing: PropertyListingDetail) -> EnvironmentReport:
        """
        Coordinates scoring agents to produce a unified environment and legal report.
        """
        logger.info(f"Coordinating environmental & legal evaluation for listing ID: {listing.id}")
        
        # 1. Run Sub-Agents
        amenities = self.amenities_agent.evaluate_amenities(listing)
        safety = self.flood_agent.evaluate_flood_risk(listing)
        legal = self.legal_agent.evaluate_legal(listing)
        
        # 2. Calculate Weighted Overall Rating
        # (Legal=25%, Flood=20%, Transit=20%, Health=15%, Education=10%, Shopping=10%)
        overall_score = (
            legal.legal_score * 0.25 +
            safety.flood_score * 0.20 +
            amenities.transit_score * 0.20 +
            amenities.health_score * 0.15 +
            amenities.education_score * 0.10 +
            amenities.shopping_score * 0.10
        )
        
        # 3. Generate Human-Readable Verdict
        aspects = []
        
        # Legal
        if legal.legal_score >= 8.0:
            aspects.append(f"legalitas sangat kuat ({legal.certificate_type})")
        elif legal.legal_score <= 4.0:
            aspects.append(f"waspada legalitas ({legal.certificate_type}, perlu cek IMB/sertifikat)")

        # Transit
        if amenities.transit_score >= 8.0:
            aspects.append("akses transportasi umum sangat baik")
        elif amenities.transit_score <= 4.0:
            aspects.append("akses transportasi umum terbatas")
            
        # Health
        if amenities.health_score >= 8.0:
            aspects.append("sangat dekat dengan fasilitas kesehatan")
        elif amenities.health_score <= 4.0:
            aspects.append("fasilitas kesehatan cukup jauh")
            
        # Education
        if amenities.education_score >= 8.0:
            aspects.append("banyak pilihan sekolah di sekitar")
            
        # Flood Risk
        if safety.flood_score >= 8.0:
            if safety.confidence == "Low":
                aspects.append("lingkungan diklaim bebas banjir (perlu verifikasi)")
            else:
                aspects.append("lingkungan aman dan bebas banjir")
        elif safety.flood_score <= 4.0:
            aspects.append("waspada risiko rawan banjir")
            
        if not aspects:
            verdict = "Kondisi lingkungan dan legalitas properti tergolong standar."
        else:
            verdict = ", ".join(aspects)
            verdict = verdict[0].upper() + verdict[1:] + "."
            
        logger.info(f"Environment & Legal report generated. Overall Score: {overall_score:.1f}/10. Verdict: {verdict}")
        
        return EnvironmentReport(
            amenities=amenities,
            safety=safety,
            legal=legal,
            overall_score=round(overall_score, 1),
            verdict=verdict
        )
