from typing import List, Optional
from pydantic import BaseModel, Field

class NearbyPlace(BaseModel):
    name: str = Field(..., description="Name of the nearby place / landmark")
    category: str = Field(..., description="Category of place (e.g. Sekolah, Kesehatan, Transportasi)")
    distance_meters: float = Field(..., description="Distance in meters from the property")

class PropertyListingSummary(BaseModel):
    id: str = Field(..., description="Unique identifier for the property listing on 99.co")
    title: str = Field(..., description="Title of the property listing")
    price_formatted: str = Field(..., description="Formatted price string, e.g., 'Rp 590 Juta'")
    price_numeric: Optional[int] = Field(None, description="Numeric representation of the price in IDR")
    location: str = Field(..., description="Location of the property (district, city)")
    property_type: str = Field(..., description="Type of property, e.g., 'rumah', 'apartemen'")
    land_size_m2: Optional[float] = Field(None, description="Land area in square meters")
    building_size_m2: Optional[float] = Field(None, description="Building area in square meters")
    bedrooms: Optional[int] = Field(None, description="Number of bedrooms")
    bathrooms: Optional[int] = Field(None, description="Number of bathrooms")
    url: str = Field(..., description="Full URL to the property detail page")
    image_url: Optional[str] = Field(None, description="URL of the primary cover image")
    agent_name: Optional[str] = Field(None, description="Name of the listing agent")
    agency_name: Optional[str] = Field(None, description="Name of the listing agency")

class PropertyListingDetail(PropertyListingSummary):
    description: Optional[str] = Field(None, description="Full text description of the property")
    images: List[str] = Field(default_factory=list, description="List of all image URLs for the property")
    latitude: Optional[float] = Field(None, description="Geographical latitude coordinate")
    longitude: Optional[float] = Field(None, description="Geographical longitude coordinate")
    certificate: Optional[str] = Field(None, description="Type of ownership certificate, e.g., SHM, HGB")
    electricity_watts: Optional[int] = Field(None, description="Electricity power capacity in Watts")
    carports: Optional[int] = Field(None, description="Number of carports or garage spaces")
    maid_bedrooms: Optional[int] = Field(None, description="Number of maid bedrooms")
    maid_bathrooms: Optional[int] = Field(None, description="Number of maid bathrooms")
    floors: Optional[int] = Field(None, description="Number of floors in the building")
    furnishing: Optional[str] = Field(None, description="Furnishing status, e.g., Unfurnished, Semi-Furnished, Fully Furnished")
    completion_year: Optional[int] = Field(None, description="Year the building was completed")
    updated_at: Optional[str] = Field(None, description="Timestamp when the listing was last updated")
    nearby_places: List[NearbyPlace] = Field(default_factory=list, description="List of nearby places/landmarks with distances")
