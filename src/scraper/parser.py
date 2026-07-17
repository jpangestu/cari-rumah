import re
import logging
from typing import Dict, Any, List, Optional
from src.models.listing import PropertyListingSummary, PropertyListingDetail, NearbyPlace

logger = logging.getLogger(__name__)

def parse_price_to_numeric(price_str: str) -> Optional[int]:
    """
    Converts Indonesian price strings to integers. 99.co usually returns raw values, 
    but we keep this utility for robustness.
    """
    if not price_str:
        return None
    
    cleaned = price_str.lower().strip()
    cleaned = cleaned.replace("rp", "").strip()
    
    multiplier = 1
    if "miliar" in cleaned or " m" in cleaned or cleaned.endswith("m"):
        multiplier = 1_000_000_000
        cleaned = re.sub(r'miliar|m', '', cleaned)
    elif "juta" in cleaned or " j" in cleaned or cleaned.endswith("j"):
        multiplier = 1_000_000
        cleaned = re.sub(r'juta|j', '', cleaned)
    elif "ribu" in cleaned or "k" in cleaned:
        multiplier = 1_000
        cleaned = re.sub(r'ribu|k', '', cleaned)
    elif "triliun" in cleaned or "t" in cleaned:
        multiplier = 1_000_000_000_000
        cleaned = re.sub(r'triliun|t', '', cleaned)
        
    cleaned = cleaned.replace(",", ".").strip()
    cleaned = re.sub(r'[^\d.]', '', cleaned)
    
    try:
        if not cleaned:
            return None
        val = float(cleaned)
        return int(val * multiplier)
    except ValueError:
        return None

def parse_listing_summary(item: Dict[str, Any]) -> Optional[PropertyListingSummary]:
    """
    Maps a raw 99.co listing dictionary from JSON to a PropertyListingSummary model.
    """
    try:
        listing_id = str(item.get("business_id") or item.get("id") or "")
        if not listing_id:
            return None
            
        title = item.get("title") or "No Title"
        
        # Price extraction
        price_obj = item.get("price", {})
        price_formatted = "Rp 0"
        price_numeric = None
        if isinstance(price_obj, dict):
            price_formatted = price_obj.get("price_tag") or "Rp 0"
            price_numeric = price_obj.get("price")
            
        if not price_numeric and price_formatted:
            price_numeric = parse_price_to_numeric(price_formatted)
            
        # Location extraction (compile district and city)
        loc_obj = item.get("location", {})
        parts = []
        if isinstance(loc_obj, dict):
            dist_obj = loc_obj.get("district")
            city_obj = loc_obj.get("city")
            if isinstance(dist_obj, dict):
                parts.append(dist_obj.get("value", ""))
            elif isinstance(dist_obj, str):
                parts.append(dist_obj)
                
            if isinstance(city_obj, dict):
                parts.append(city_obj.get("value", ""))
            elif isinstance(city_obj, str):
                parts.append(city_obj)
                
        location = ", ".join([p for p in parts if p])
        if not location:
            location = item.get("full_address", "").strip() or "Unknown Location"
            
        # Attributes
        attrs = item.get("attributes", {})
        property_type = "rumah"
        if isinstance(attrs, dict):
            type_obj = attrs.get("property_type")
            if isinstance(type_obj, dict):
                property_type = type_obj.get("value") or "rumah"
            elif isinstance(type_obj, str):
                property_type = type_obj
                
        # Room details
        bedrooms = attrs.get("bedrooms") if isinstance(attrs, dict) else None
        bathrooms = attrs.get("bathrooms") if isinstance(attrs, dict) else None
        
        # Land and Building sizes
        land_size_m2 = None
        building_size_m2 = None
        if isinstance(attrs, dict):
            land_obj = attrs.get("land_area", {})
            if isinstance(land_obj, dict) and land_obj.get("value"):
                try:
                    land_size_m2 = float(land_obj["value"])
                except ValueError:
                    pass
            built_obj = attrs.get("builtup_area", {})
            if isinstance(built_obj, dict) and built_obj.get("value"):
                try:
                    building_size_m2 = float(built_obj["value"])
                except ValueError:
                    pass
                    
        # URL mapping
        url_path = item.get("url") or ""
        if url_path and not url_path.startswith("http"):
            if not url_path.startswith("/"):
                url_path = "/" + url_path
            
            # Check if this is a developer project or a classified listing
            # Developer projects on 99.co are under /id/projects/
            # Classifieds are under /id/properti/
            is_project = "-cp-" not in url_path
            
            if is_project:
                if not url_path.startswith("/id/projects/"):
                    if url_path.startswith("/id/properti/"):
                        url_path = url_path.replace("/id/properti/", "/id/projects/", 1)
                    else:
                        url_path = "/id/projects" + url_path
            else:
                if not url_path.startswith("/id/properti/"):
                    url_path = "/id/properti" + url_path
                    
            url = f"https://www.99.co{url_path}"
        else:
            url = url_path or ""
        
        # Image URL mapping
        image_url = None
        media = item.get("media", [])
        if isinstance(media, list) and len(media) > 0:
            for med in media:
                if isinstance(med, dict):
                    url_candidate = med.get("url") or med.get("src")
                    if not url_candidate and "media_info" in med:
                        info_list = med.get("media_info", [])
                        if isinstance(info_list, list) and len(info_list) > 0:
                            first_info = info_list[0]
                            if isinstance(first_info, dict):
                                url_candidate = first_info.get("url") or first_info.get("src")
                    if url_candidate:
                        image_url = url_candidate
                        break
                
        # Agent / Agency mapping
        agent_name = None
        agency_name = None
        agent_obj = item.get("agent", {})
        if isinstance(agent_obj, dict):
            agent_name = agent_obj.get("name")
            agency_obj = agent_obj.get("agency", {})
            if isinstance(agency_obj, dict):
                agency_name = agency_obj.get("name")
                
        return PropertyListingSummary(
            id=listing_id,
            title=title,
            price_formatted=price_formatted,
            price_numeric=price_numeric,
            location=location,
            property_type=property_type,
            land_size_m2=land_size_m2,
            building_size_m2=building_size_m2,
            bedrooms=bedrooms,
            bathrooms=bathrooms,
            url=url,
            image_url=image_url,
            agent_name=agent_name,
            agency_name=agency_name
        )
    except Exception as e:
        logger.error(f"Error parsing 99.co listing summary: {e}")
        return None

def parse_listings_from_json(data: Dict[str, Any]) -> List[PropertyListingSummary]:
    """
    Extracts listings from 99.co search page NEXT_DATA JSON.
    Groups are flat-mapped to construct a list of summaries.
    """
    page_props = data.get("props", {}).get("pageProps", {})
    search_data = page_props.get("data", {})
    raw_listings = search_data.get("listings", [])
    
    flat_items = []
    for group in raw_listings:
        if isinstance(group, dict) and "data" in group:
            group_data = group["data"]
            if isinstance(group_data, list):
                for item in group_data:
                    if isinstance(item, dict):
                        flat_items.append(item)
        elif isinstance(group, dict):
            flat_items.append(group)
            
    summaries = []
    for item in flat_items:
        summary = parse_listing_summary(item)
        if summary:
            summaries.append(summary)
            
    return summaries

def extract_pois_from_description(description: str) -> List[NearbyPlace]:
    """
    Parses listing description to extract custom landmarks and travel times/distances
    mentioned by the agent (e.g. '4 menit ke Stasiun Cibinong', '2 km dari tol').
    """
    if not description:
        return []
    
    # Pattern to match: <number> <unit> ke/dari/menuju <landmark>
    # Landmark group matches up to 40 characters excluding newlines, commas, periods, colons, or parentheses.
    pattern = r'(\d+(?:\.\d+)?)\s*(menit|min|km|meter|m)\s*(?:ke|dari|menuju|ke\s*arah)\s+([^\n\r.,:;()]{3,40})'
    matches = re.findall(pattern, description, re.IGNORECASE)
    
    extracted = []
    for val_str, unit, landmark in matches:
        landmark = landmark.strip()
        # Clean trailing adjectives or filler words
        landmark = re.sub(r'\s+(dan|atau|yg|yang|dengan|dengan\s*akses|lokasi|strategis)\s*$', '', landmark, flags=re.IGNORECASE).strip()
        if len(landmark) < 3:
            continue
            
        unit = unit.lower()
        try:
            val = float(val_str)
            if unit in ['km']:
                dist_m = val * 1000.0
            elif unit in ['meter', 'm']:
                dist_m = val
            else: # menit or min
                dist_m = val * 400.0 # 24 km/h average speed in urban traffic
        except ValueError:
            continue
            
        # Category classification based on name keywords
        name_lower = landmark.lower()
        if any(kw in name_lower for kw in ["stasiun", "terminal", "halte", "gerbang tol", "tol", "krl", "mrt", "lrt"]):
            category = "Transit"
        elif any(kw in name_lower for kw in ["rs", "rumah sakit", "klinik", "puskesmas", "apotek", "medical"]):
            category = "Kesehatan"
        elif any(kw in name_lower for kw in ["sd", "smp", "sma", "sekolah", "universitas", "kampus", "tk", "paud", "stie", "stein", "akadem"]):
            category = "Sekolah"
        elif any(kw in name_lower for kw in ["mall", "pasar", "supermarket", "minimarket", "alfamart", "indomaret", "plaza"]):
            category = "Belanja"
        else:
            category = "Others"
            
        extracted.append(NearbyPlace(
            name=landmark,
            category=category,
            distance_meters=dist_m
        ))
        
    return extracted

def parse_listing_detail(data: Dict[str, Any], summary: PropertyListingSummary) -> PropertyListingDetail:
    """
    Maps detailed property specifications and POIs from 99.co detail page NEXT_DATA JSON.
    """
    page_props = data.get("props", {}).get("pageProps", {})
    detail_data = page_props.get("data", {})
    
    # Description
    description = detail_data.get("description") or ""
    
    # Location coordinates
    latitude = None
    longitude = None
    pin = detail_data.get("location_pin", {})
    if isinstance(pin, dict) and pin.get("lat"):
        latitude = pin.get("lat")
        longitude = pin.get("long") or pin.get("lon") or pin.get("longitude")
    else:
        # Fallback for projects
        loc = detail_data.get("location", {})
        if isinstance(loc, dict):
            dist_coords = loc.get("district", {}).get("coordinate", {})
            if isinstance(dist_coords, dict) and dist_coords.get("lat"):
                latitude = dist_coords.get("lat")
                longitude = dist_coords.get("lng") or dist_coords.get("long")
                
    if latitude is not None:
        try:
            latitude = float(latitude)
        except ValueError:
            latitude = None
    if longitude is not None:
        try:
            longitude = float(longitude)
        except ValueError:
            longitude = None
        
    # Images list
    images = []
    media_list = detail_data.get("media", [])
    if isinstance(media_list, list):
        for med in media_list:
            if isinstance(med, dict):
                img_url = med.get("url") or med.get("src")
                if not img_url and "media_info" in med:
                    info_list = med.get("media_info", [])
                    if isinstance(info_list, list):
                        for info in info_list:
                            if isinstance(info, dict):
                                u = info.get("url") or info.get("src")
                                if u:
                                    images.append(u)
                elif img_url:
                    images.append(img_url)
                    
    if not images and summary.image_url:
        images.append(summary.image_url)
        
    # Specifications
    attrs = detail_data.get("attributes", {})
    
    # Certificate
    certificate = None
    cert_obj = attrs.get("certificate", {})
    if isinstance(cert_obj, dict):
        certificate = cert_obj.get("value")
    elif isinstance(cert_obj, str):
        certificate = cert_obj
        
    # Electricity watts
    electricity_watts = None
    elec_obj = attrs.get("electricity", {})
    elec_val = None
    if isinstance(elec_obj, dict):
        elec_val = elec_obj.get("value")
    elif isinstance(elec_obj, str):
        elec_val = elec_obj
        
    if elec_val:
        elec_match = re.search(r'(\d+)', str(elec_val))
        if elec_match:
            electricity_watts = int(elec_match.group(1))
            
    # Carports / Garages
    carports = attrs.get("carports") or attrs.get("garages")
    
    # Maid beds / baths
    maid_bedrooms = attrs.get("maid_bedrooms")
    maid_bathrooms = attrs.get("maid_bathrooms")
    
    # Floors
    floors = attrs.get("floors")
    
    # Furnishing
    furnishing = None
    interior_obj = attrs.get("interior", {})
    if isinstance(interior_obj, dict):
        furnishing = interior_obj.get("value")
    elif isinstance(interior_obj, str):
        furnishing = interior_obj
        
    # Completion year
    completion_year = attrs.get("year_built")
    if completion_year == 0:
        completion_year = None
        
    # Updated time
    updated_at = detail_data.get("timestamps", {}).get("updated_at")
    if updated_at:
        updated_at = str(updated_at)
        
    PROJECT_POI_TYPE_MAP = {
        1: "Keuangan",
        2: "Transit",
        3: "Kuliner",
        4: "Kesehatan",
        5: "Sekolah",
        6: "Belanja",
        7: "Layanan",
        8: "Transit"
    }

    # Points of Interest (Nearby Places)
    # 1. First extract custom POIs explicitly described by the agent in the description text
    nearby_places = extract_pois_from_description(description)
    
    # 2. Then retrieve the general platform-injected POI list
    # 99.co exposes POI data list in pageProps.poiData or pageProps.data.poi
    poi_list = page_props.get("poiData") or detail_data.get("poi") or detail_data.get("property_point_of_interest") or []
    
    # Project/Developer listings on 99.co differ from classified ads
    is_project = "/projects/" in (summary.url or "") or "project_clusters" in detail_data or "developer" in detail_data

    if isinstance(poi_list, list):
        for p in poi_list:
            if isinstance(p, dict):
                name = p.get("name")
                
                cat_obj = p.get("area_poi_type") or p.get("point_of_interest_type") or {}
                if isinstance(cat_obj, dict):
                    category = cat_obj.get("value") or "Others"
                elif cat_obj:
                    category = str(cat_obj)
                else:
                    # Fallback to type_id for developer project POIs
                    type_id = p.get("type_id")
                    category = PROJECT_POI_TYPE_MAP.get(type_id, "Others")
                
                # Handle distance conversion to meters
                distance_val = p.get("distance", 0)
                unit = str(p.get("distance_unit", "")).upper().strip()
                try:
                    distance = float(distance_val)
                    if unit == "KM" or unit == "KILOMETER":
                        distance_meters = distance * 1000
                    elif is_project and not unit and distance < 120:
                        # For developer projects, distance is often in travel-time minutes.
                        # Assuming an average urban speed of 24 km/h (400 meters/minute).
                        distance_meters = distance * 400
                    else:
                        distance_meters = distance
                except (ValueError, TypeError):
                    distance_meters = 0.0
                    
                if name:
                    nearby_places.append(NearbyPlace(
                        name=name,
                        category=category,
                        distance_meters=distance_meters
                    ))
                    
    summary_dict = summary.model_dump()
    if not summary_dict.get("image_url") and images:
        summary_dict["image_url"] = images[0]

    return PropertyListingDetail(
        **summary_dict,
        description=description,
        images=images,
        latitude=latitude,
        longitude=longitude,
        certificate=certificate,
        electricity_watts=electricity_watts,
        carports=carports,
        maid_bedrooms=maid_bedrooms,
        maid_bathrooms=maid_bathrooms,
        floors=floors,
        furnishing=furnishing,
        completion_year=completion_year,
        updated_at=updated_at,
        nearby_places=nearby_places
    )
