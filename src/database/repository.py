import logging
from typing import List, Dict, Any, Optional, Tuple
import json
from src.database.db import get_db_connection
from src.models.listing import PropertyListingDetail, NearbyPlace
from src.models.scores import EnvironmentReport, AmenitiesScores, FloodSafetyScore, LegalScore

logger = logging.getLogger(__name__)

def is_listing_scraped(listing_id: str) -> bool:
    """
    Checks if a listing ID already exists in the database.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT 1 FROM listings WHERE id = ? LIMIT 1;", (listing_id,))
        result = cursor.fetchone()
        return result is not None
    except Exception as e:
        logger.error(f"Error checking listing existence: {e}")
        return False
    finally:
        conn.close()

def save_property_listing(detail: PropertyListingDetail, report: EnvironmentReport):
    """
    Saves or updates a PropertyListingDetail and its corresponding EnvironmentReport 
    and NearbyPlaces list inside a single database transaction.
    """
    logger.info(f"Saving listing ID {detail.id} to database...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. Insert or replace listing core details
        cursor.execute("""
        INSERT OR REPLACE INTO listings (
            id, title, price_formatted, price_numeric, location, property_type,
            land_size_m2, building_size_m2, bedrooms, bathrooms, url, image_url,
            agent_name, agency_name, description, latitude, longitude, certificate,
            electricity_watts, carports, floors, furnishing, completion_year, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            detail.id,
            detail.title,
            detail.price_formatted,
            detail.price_numeric,
            detail.location,
            detail.property_type,
            detail.land_size_m2,
            detail.building_size_m2,
            detail.bedrooms,
            detail.bathrooms,
            detail.url,
            detail.image_url,
            detail.agent_name,
            detail.agency_name,
            detail.description,
            detail.latitude,
            detail.longitude,
            detail.certificate,
            detail.electricity_watts,
            detail.carports,
            detail.floors,
            detail.furnishing,
            detail.completion_year,
            detail.updated_at
        ))
        
        # 2. Clear old POIs for this listing (to avoid duplication on updates)
        cursor.execute("DELETE FROM nearby_places WHERE listing_id = ?;", (detail.id,))
        
        # 3. Insert nearby places (POIs)
        for poi in detail.nearby_places:
            cursor.execute("""
            INSERT INTO nearby_places (listing_id, name, category, distance_meters)
            VALUES (?, ?, ?, ?);
            """, (detail.id, poi.name, poi.category, poi.distance_meters))
            
        # 4. Insert or replace environment report scorecard
        cursor.execute("""
        INSERT OR REPLACE INTO environment_reports (
            listing_id, transit_score, education_score, health_score, shopping_score,
            flood_score, flood_confidence, legal_score, certificate_type,
            certificate_score, imb_pbg_verified, legal_risk_flags, legal_verdict,
            overall_score, verdict
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            detail.id,
            report.amenities.transit_score,
            report.amenities.education_score,
            report.amenities.health_score,
            report.amenities.shopping_score,
            report.safety.flood_score,
            report.safety.confidence,
            report.legal.legal_score if report.legal else 5.0,
            report.legal.certificate_type if report.legal else "SHM",
            report.legal.certificate_score if report.legal else 5.0,
            1 if (report.legal and report.legal.imb_pbg_verified) else 0,
            json.dumps(report.legal.risk_flags if report.legal else []),
            report.legal.legal_verdict if report.legal else "",
            report.overall_score,
            report.verdict
        ))
        
        conn.commit()
        logger.info(f"Listing ID {detail.id} and environment report saved successfully.")
    except Exception as e:
        conn.rollback()
        logger.error(f"Failed to save listing ID {detail.id} to database: {e}")
        raise e
    finally:
        conn.close()

def get_all_properties(limit: int = 100, offset: int = 0) -> List[Tuple[PropertyListingDetail, EnvironmentReport]]:
    """
    Fetches all listings and their corresponding environment reports from the database.
    Reconstructs Pydantic model tuples.
    Uses pagination to prevent memory exhaustion.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    properties_list = []
    
    try:
        # Select all listings joined with environment reports
        cursor.execute("""
        SELECT * FROM listings l
        LEFT JOIN environment_reports r ON l.id = r.listing_id
        LIMIT ? OFFSET ?;
        """, (limit, offset))
        rows = cursor.fetchall()
        
        pois_by_listing = {}
        if rows:
            listing_ids = [row["id"] for row in rows]
            placeholders = ",".join("?" * len(listing_ids))
            # Fetch POIs only for the current batch of listings to eliminate N+1 queries and memory explosion
            cursor.execute(f"SELECT listing_id, name, category, distance_meters FROM nearby_places WHERE listing_id IN ({placeholders});", tuple(listing_ids))
            poi_rows = cursor.fetchall()
            
            for p in poi_rows:
                lid = p["listing_id"]
                if lid not in pois_by_listing:
                    pois_by_listing[lid] = []
                pois_by_listing[lid].append(
                    NearbyPlace(
                        name=p["name"],
                        category=p["category"],
                        distance_meters=p["distance_meters"]
                    )
                )
        
        for row in rows:
            # Reconstruct details
            listing_id = row["id"]
            nearby_places = pois_by_listing.get(listing_id, [])
            
            # Construct PropertyListingDetail model
            detail = PropertyListingDetail(
                id=listing_id,
                title=row["title"],
                price_formatted=row["price_formatted"],
                price_numeric=row["price_numeric"],
                location=row["location"],
                property_type=row["property_type"],
                land_size_m2=row["land_size_m2"],
                building_size_m2=row["building_size_m2"],
                bedrooms=row["bedrooms"],
                bathrooms=row["bathrooms"],
                url=row["url"],
                image_url=row["image_url"],
                agent_name=row["agent_name"],
                agency_name=row["agency_name"],
                description=row["description"],
                latitude=row["latitude"],
                longitude=row["longitude"],
                certificate=row["certificate"],
                electricity_watts=row["electricity_watts"],
                carports=row["carports"],
                floors=row["floors"],
                furnishing=row["furnishing"],
                completion_year=row["completion_year"],
                updated_at=row["updated_at"],
                nearby_places=nearby_places
            )
            
            # Construct EnvironmentReport
            amenities = AmenitiesScores(
                transit_score=row["transit_score"] if row["transit_score"] is not None else 5.0,
                education_score=row["education_score"] if row["education_score"] is not None else 5.0,
                health_score=row["health_score"] if row["health_score"] is not None else 5.0,
                shopping_score=row["shopping_score"] if row["shopping_score"] is not None else 5.0
            )
            safety = FloodSafetyScore(
                flood_score=row["flood_score"] if row["flood_score"] is not None else 5.0,
                confidence=row["flood_confidence"] or "Low",
                risk_factors=[]
            )
            
            # Reconstruct LegalScore safely from sqlite Row keys
            keys = row.keys()
            risk_flags_raw = row["legal_risk_flags"] if "legal_risk_flags" in keys and row["legal_risk_flags"] else "[]"
            try:
                risk_flags = json.loads(risk_flags_raw)
            except Exception:
                risk_flags = []

            legal = LegalScore(
                legal_score=row["legal_score"] if "legal_score" in keys and row["legal_score"] is not None else 5.0,
                certificate_type=row["certificate_type"] if "certificate_type" in keys and row["certificate_type"] else (row["certificate"] or "Unknown"),
                certificate_score=row["certificate_score"] if "certificate_score" in keys and row["certificate_score"] is not None else 5.0,
                imb_pbg_verified=(row["imb_pbg_verified"] == 1) if "imb_pbg_verified" in keys and row["imb_pbg_verified"] is not None else False,
                risk_flags=risk_flags,
                legal_verdict=row["legal_verdict"] if "legal_verdict" in keys and row["legal_verdict"] else ""
            )
            
            report = EnvironmentReport(
                amenities=amenities,
                safety=safety,
                legal=legal,
                overall_score=row["overall_score"] if row["overall_score"] is not None else 5.0,
                verdict=row["verdict"] or ""
            )
            
            properties_list.append((detail, report))
            
    except Exception as e:
        logger.error(f"Error fetching all properties from database: {e}")
    finally:
        conn.close()
        
    return properties_list
