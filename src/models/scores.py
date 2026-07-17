from typing import List
from pydantic import BaseModel, Field

class AmenitiesScores(BaseModel):
    transit_score: float = Field(..., description="Score for access to public transportation (0-10)")
    education_score: float = Field(..., description="Score for education facilities (0-10)")
    health_score: float = Field(..., description="Score for healthcare facilities (0-10)")
    shopping_score: float = Field(..., description="Score for shopping/grocery convenience (0-10)")

class FloodSafetyScore(BaseModel):
    flood_score: float = Field(..., description="Flood safety score (0-10 where 10 = fully safe, 0 = extremely high risk)")
    confidence: str = Field(..., description="Confidence level of the scoring (High, Medium, Low)")
    risk_factors: List[str] = Field(default_factory=list, description="List of risk or safety factors identified")

class LegalScore(BaseModel):
    legal_score: float = Field(..., description="Overall legal security score (0-10)")
    certificate_type: str = Field(..., description="Standardized certificate type (SHM, HGB, Strata, AJB, Girik, Unknown)")
    certificate_score: float = Field(..., description="Certificate weight score (0-10)")
    imb_pbg_verified: bool = Field(False, description="Whether IMB/PBG permit is explicitly mentioned")
    risk_flags: List[str] = Field(default_factory=list, description="List of identified legal risks or red flags")
    legal_verdict: str = Field(..., description="Indonesian legal analysis verdict")

class EnvironmentReport(BaseModel):
    amenities: AmenitiesScores = Field(..., description="Accessibility scorecard for public amenities")
    safety: FloodSafetyScore = Field(..., description="Safety and flood risk scorecard")
    legal: LegalScore = Field(..., description="Legal due diligence scorecard")
    overall_score: float = Field(..., description="Weighted environment score (0-10)")
    verdict: str = Field(..., description="Short text verdict summarizing the surroundings")

