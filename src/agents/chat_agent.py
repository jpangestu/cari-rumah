import os
import logging
import sqlite3
import json
from typing import List, Dict, Any, Optional, Tuple
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from dotenv import load_dotenv
from src.database.db import get_db_connection
from src.ingest import run_ingestion

# Import LangGraph requirements
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict

# Guarantee environment variables are loaded
load_dotenv()

logger = logging.getLogger(__name__)

class ParsedSearchQuery(BaseModel):
    location: Optional[str] = Field(None, description="Location search query (e.g. 'depok', 'cinere', 'margonda'). If no location is mentioned, leave as null.")
    max_price: Optional[int] = Field(None, description="Maximum price limit in IDR (Indonesian Rupiah). Convert units like 'Miliar' (M) to 1,000,000,000 and 'Juta' to 1,000,000. E.g. '1.2 M' -> 1200000000. If no max price is mentioned, leave as null.")
    min_price: Optional[int] = Field(None, description="Minimum price limit in IDR. Convert similarly. Leave as null if not mentioned.")
    property_type: Optional[str] = Field(None, description="Property type requested, such as 'rumah', 'apartemen', 'ruko', 'tanah'. Leave null if not specified.")
    min_bedrooms: Optional[int] = Field(None, description="Minimum number of bedrooms requested. If no bedrooms mentioned, leave as null.")
    min_bathrooms: Optional[int] = Field(None, description="Minimum number of bathrooms requested. If no bathrooms mentioned, leave as null.")
    min_land_size: Optional[float] = Field(None, description="Minimum land area (luas tanah) in square meters. Leave null if not mentioned.")
    min_building_size: Optional[float] = Field(None, description="Minimum building area (luas bangunan) in square meters. Leave null if not mentioned.")
    min_overall_score: Optional[float] = Field(None, description="Minimum overall environment or neighborhood score (0-10) requested. E.g. 'bagus' -> 7.0, 'sangat strategis' -> 8.0. If not mentioned, leave as null.")
    prioritize_transit: bool = Field(False, description="True if the user emphasizes close public transportation like KRL stations, bus terminals, toll access, or MRT.")
    prioritize_schools: bool = Field(False, description="True if the user emphasizes schools, education facilities, or universities.")
    prioritize_health: bool = Field(False, description="True if the user emphasizes hospitals, clinics, or medical centers.")
    prioritize_shopping: bool = Field(False, description="True if the user emphasizes proximity to malls, markets, or supermarkets.")
    require_flood_free: bool = Field(False, description="True if the user demands safety from flood (bebas banjir).")
    require_shm: bool = Field(False, description="True if the user explicitly demands SHM (Sertifikat Hak Milik).")
    require_imb: bool = Field(False, description="True if the user explicitly demands verified IMB / PBG building permit.")
    prioritize_legal: bool = Field(False, description="True if the user emphasizes clear legal status, SHM certificate, or KPR-ready documentation.")
    specific_poi: Optional[str] = Field(None, description="A specific point of interest or public place the user wants to be near, such as 'stasiun', 'mrt', 'mall', 'rumah sakit', 'bandara', 'sekolah', 'tol'. Leave null if not mentioned.")

# Define LangGraph State Schema
class AgentState(TypedDict):
    user_message: str
    parsed_query: Optional[ParsedSearchQuery]
    cache_missed: bool
    matching_ids: List[str]
    recommended_ids: List[str]
    matches: List[Dict[str, Any]]
    response_text: str

class ChatAgent:
    """
    Agent responsible for managing conversational interactions with users,
    parsing natural language queries, running SQL matching, and coordinating cache-miss scraping
    orchestrated using LangGraph.
    """

    def __init__(self):
        # Automatically loads GEMINI_API_KEY from .env
        self.client = genai.Client(
            http_options=types.HttpOptions(timeout=15000)
        )
        logger.info("ChatAgent initialized. Building LangGraph workflow...")
        
        # Build LangGraph Workflow Graph
        workflow = StateGraph(AgentState)
        
        # Define Nodes
        workflow.add_node("parse_intent_node", self.parse_intent_node)
        workflow.add_node("check_cache_node", self.check_cache_node)
        workflow.add_node("query_db_node", self.query_db_node)
        workflow.add_node("generate_response_node", self.generate_response_node)
        
        # Build connections (Edges)
        workflow.add_edge(START, "parse_intent_node")
        workflow.add_edge("parse_intent_node", "check_cache_node")
        
        # Directly route to query_db_node (Disables dynamic scraping on Render to save memory)
        workflow.add_edge("check_cache_node", "query_db_node")
        
        # query_db_node -> generate_response_node
        workflow.add_edge("query_db_node", "generate_response_node")
        
        # generate_response_node -> END
        workflow.add_edge("generate_response_node", END)
        
        # Compile Graph
        self.graph = workflow.compile()
        
        # Export compiled graph's Mermaid diagram to project root
        self._export_graph_visualization()

    def _export_graph_visualization(self):
        try:
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
            diag_path = os.path.join(project_root, "graph_architecture.md")
            if os.path.exists(diag_path):
                return # Skip if already generated to prevent unnecessary disk I/O on every startup
            
            mermaid_diagram = self.graph.get_graph().draw_mermaid()
            with open(diag_path, "w", encoding="utf-8") as f:
                f.write(f"# Compiled LangGraph Architecture\n\n```mermaid\n{mermaid_diagram}\n```\n")
            logger.info(f"Saved LangGraph architecture diagram to {diag_path}")
        except Exception as e:
            logger.warning(f"Could not export graph architecture diagram: {e}")

    # ==========================================
    # LANGGRAPH NODES
    # ==========================================
    def parse_intent_node(self, state: AgentState) -> Dict[str, Any]:
        """Node to extract search intent parameters from the user prompt."""
        parsed = self.parse_intent(state["user_message"])
        return {"parsed_query": parsed}

    def check_cache_node(self, state: AgentState) -> Dict[str, Any]:
        """Node to evaluate cache status for the parsed query location."""
        query = state["parsed_query"]
        if not query or not query.location:
            return {"cache_missed": False}

        location = query.location.strip().lower()
        location_map = {
            "jaksel": "jakarta selatan",
            "jaktim": "jakarta timur",
            "jakbar": "jakarta barat",
            "jakut": "jakarta utara",
            "jakpus": "jakarta pusat"
        }
        location = location_map.get(location, location)

        conn = get_db_connection()
        cursor = conn.cursor()
        scraped_count = 0
        try:
            # Check count of listings physically located in this target city/district
            cursor.execute(
                "SELECT COUNT(*) FROM listings WHERE LOWER(location) LIKE ?;",
                (f"%{location}%",)
            )
            scraped_count = cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Error checking cached listing counts: {e}")
        finally:
            conn.close()

        is_missing = (scraped_count == 0)
        return {"cache_missed": is_missing}

    def ingest_listings_node(self, state: AgentState) -> Dict[str, Any]:
        """Node to crawl 99.co for a cache miss location."""
        query = state["parsed_query"]
        location = query.location or "indonesia"
        loc = location.strip().lower()
        location_map = {
            "jaksel": "jakarta selatan",
            "jaktim": "jakarta timur",
            "jakbar": "jakarta barat",
            "jakut": "jakarta utara",
            "jakpus": "jakarta pusat"
        }
        location = location_map.get(loc, loc)

        logger.info(f"LangGraph Ingestion Node: CACHE MISS for location '{location}'. Triggering scraper pipeline...")
        try:
            # Inline ingestion execution for 20 listings on cache miss
            run_ingestion(location=location, action="jual", prop_type="rumah", limit=20)
        except Exception as e:
            logger.error(f"Failed to run dynamic cache-miss ingestion: {e}")
        return {"cache_missed": True}

    def query_db_node(self, state: AgentState) -> Dict[str, Any]:
        """Node to retrieve and rank listings matching intent parameters from SQLite."""
        query = state["parsed_query"]
        matching_ids, recommended_ids, matches = self.query_database_for_matches(query)
        return {"matching_ids": matching_ids, "recommended_ids": recommended_ids, "matches": matches}

    def generate_response_node(self, state: AgentState) -> Dict[str, Any]:
        """Node to generate conversational feedback recommendation using Gemini."""
        response_text = self.generate_chat_response(
            user_message=state["user_message"],
            parsed_query=state["parsed_query"],
            matches=state["matches"],
            cache_missed=state["cache_missed"]
        )
        return {"response_text": response_text}

    # ==========================================
    # ROUTER FUNCTIONS
    # ==========================================
    def should_scrape(self, state: AgentState) -> str:
        """Determines if the flow needs to execute scraping or query immediately."""
        if state.get("cache_missed", False):
            return "ingest_listings_node"
        return "query_db_node"

    # ==========================================
    # CORE REASONING UTILITIES (ORIGINAL CODE)
    # ==========================================
    def parse_intent(self, user_message: str) -> ParsedSearchQuery:
        """
        Calls Gemini using Structured Outputs to extract query parameters.
        """
        logger.info(f"Parsing intent for user message: '{user_message}'")
        prompt = f"Analyze the following user query for finding a house and extract search parameters: '{user_message}'"
        
        try:
            response = self.client.models.generate_content(
                model='gemini-flash-lite-latest',
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=ParsedSearchQuery,
                    temperature=0.1
                ),
            )
            parsed = ParsedSearchQuery.model_validate_json(response.text)
            logger.info(f"Parsed parameters successfully: {parsed.model_dump()}")
            return parsed
        except Exception as e:
            logger.error(f"Error parsing user intent: {e}")
            return ParsedSearchQuery()

    def query_database_for_matches(self, query: ParsedSearchQuery) -> Tuple[List[str], List[Dict[str, Any]]]:
        """
        Builds and executes SQL queries matching parsed intent parameters.
        Returns a list of matching listing IDs and a list of full listing dictionary objects.
        """
        conn = get_db_connection()
        cursor = conn.cursor()
        
        sql = """
        SELECT l.*, r.transit_score, r.education_score, r.health_score, r.shopping_score, r.flood_score,
               r.legal_score, r.certificate_type, r.imb_pbg_verified, r.legal_verdict, r.overall_score, r.verdict,
        (
            (CASE WHEN :max_price IS NOT NULL AND l.price_numeric <= :max_price THEN 5.0 ELSE 0.0 END) +
            (CASE WHEN :min_price IS NOT NULL AND l.price_numeric >= :min_price THEN 3.0 ELSE 0.0 END) +
            (CASE 
                WHEN :beds IS NOT NULL AND l.bedrooms = :beds THEN 15.0 
                WHEN :beds IS NOT NULL AND l.bedrooms = :beds + 1 THEN 8.0 
                WHEN :beds IS NOT NULL AND l.bedrooms = :beds + 2 THEN 3.0 
                WHEN :beds IS NOT NULL AND l.bedrooms > :beds + 2 THEN -10.0 
                WHEN :beds IS NOT NULL AND l.bedrooms < :beds THEN -5.0
                ELSE 0.0 
            END) +
            (CASE WHEN :baths IS NOT NULL AND l.bathrooms >= :baths THEN 4.0 ELSE 0.0 END) +
            (CASE WHEN :land IS NOT NULL AND l.land_size_m2 >= :land THEN 3.0 ELSE 0.0 END) +
            (CASE WHEN :building IS NOT NULL AND l.building_size_m2 >= :building THEN 3.0 ELSE 0.0 END) +
            (CASE WHEN :prop_type IS NOT NULL AND LOWER(l.property_type) LIKE '%' || :prop_type || '%' THEN 10.0 ELSE 0.0 END) +
            (CASE WHEN :score IS NOT NULL AND r.overall_score >= :score THEN 3.0 ELSE 0.0 END) +
            (CASE WHEN :p_transit = 1 AND r.transit_score >= 6.0 THEN 5.0 ELSE 0.0 END) +
            (CASE WHEN :p_schools = 1 AND r.education_score >= 6.0 THEN 5.0 ELSE 0.0 END) +
            (CASE WHEN :p_health = 1 AND r.health_score >= 6.0 THEN 5.0 ELSE 0.0 END) +
            (CASE WHEN :p_shopping = 1 AND r.shopping_score >= 6.0 THEN 5.0 ELSE 0.0 END) +
            (CASE WHEN :r_flood = 1 AND r.flood_score >= 7.0 THEN 5.0 ELSE 0.0 END) +
            (CASE WHEN :r_shm = 1 AND (LOWER(r.certificate_type) LIKE '%shm%' OR LOWER(l.certificate) LIKE '%shm%') THEN 5.0 ELSE 0.0 END) +
            (CASE WHEN :r_imb = 1 AND r.imb_pbg_verified = 1 THEN 3.0 ELSE 0.0 END) +
            (CASE WHEN :p_legal = 1 AND r.legal_score >= 7.0 THEN 5.0 ELSE 0.0 END) +
            COALESCE(r.overall_score, 0.0)
        ) AS rank_score
        FROM listings l
        LEFT JOIN environment_reports r ON l.id = r.listing_id
        WHERE 1=1
        """
        params = {
            "p_transit": 1 if query.prioritize_transit else 0,
            "p_schools": 1 if query.prioritize_schools else 0,
            "p_health": 1 if query.prioritize_health else 0,
            "p_shopping": 1 if query.prioritize_shopping else 0,
            "r_flood": 1 if query.require_flood_free else 0,
            "r_shm": 1 if query.require_shm else 0,
            "r_imb": 1 if query.require_imb else 0,
            "p_legal": 1 if query.prioritize_legal else 0,
            "max_price": query.max_price,
            "min_price": query.min_price,
            "beds": query.min_bedrooms,
            "baths": query.min_bathrooms,
            "land": query.min_land_size,
            "building": query.min_building_size,
            "prop_type": query.property_type.lower() if query.property_type else None,
            "score": query.min_overall_score
        }

        if query.location:
            loc = query.location.strip().lower()
            location_map = {
                "jaksel": "jakarta selatan",
                "jaktim": "jakarta timur",
                "jakbar": "jakarta barat",
                "jakut": "jakarta utara",
                "jakpus": "jakarta pusat"
            }
            loc = location_map.get(loc, loc)

            sql += " AND LOWER(l.location) LIKE :loc"
            params["loc"] = f"%{loc}%"

        # Apply hard filters to avoid returning results out of budget or required specs
        if query.max_price is not None:
            sql += " AND l.price_numeric <= :max_price"
        if query.min_price is not None:
            sql += " AND l.price_numeric >= :min_price"
        if query.property_type is not None:
            sql += " AND LOWER(l.property_type) LIKE '%' || :prop_type || '%'"
        if query.min_bedrooms is not None:
            sql += " AND l.bedrooms >= :beds"
        if query.min_bathrooms is not None:
            sql += " AND l.bathrooms >= :baths"
        if query.min_land_size is not None:
            sql += " AND l.land_size_m2 >= :land"
        if query.min_building_size is not None:
            sql += " AND l.building_size_m2 >= :building"
        if query.specific_poi is not None:
            sql += " AND EXISTS (SELECT 1 FROM nearby_places np WHERE np.listing_id = l.id AND (LOWER(np.name) LIKE :poi OR LOWER(np.category) LIKE :poi))"
            params["poi"] = f"%{query.specific_poi.strip().lower()}%"

        # Sort by calculated rank score descending
        sql += " ORDER BY rank_score DESC;"

        matching_ids = []
        matching_listings = []
        
        try:
            logger.info(f"Executing match query: {sql} | Params: {params}")
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            
            for row in rows:
                row_dict = dict(row)
                matching_listings.append(row_dict)
                
            # All IDs that match the search
            matching_ids = [row["id"] for row in matching_listings]
            
            # Only mark the top 3 as explicitly "Recommended" IDs for the frontend UI
            recommended_ids = [row["id"] for row in matching_listings[:3]]
                
        except Exception as e:
            logger.error(f"Error querying matches: {e}")
        finally:
            conn.close()
            
        return matching_ids, recommended_ids, matching_listings

    def generate_chat_response(
        self,
        user_message: str,
        parsed_query: ParsedSearchQuery,
        matches: List[Dict[str, Any]],
        cache_missed: bool
    ) -> str:
        """
        Calls Gemini to compile a polite, conversational recommendation in Indonesian.
        """
        matches_summary = ""
        for idx, item in enumerate(matches[:3]):
            legal_score_str = item.get('legal_score', 'N/A')
            cert_type_str = item.get('certificate_type', item.get('certificate', 'Unknown'))
            imb_str = "Verified" if item.get('imb_pbg_verified') else "Not explicitly listed"
            matches_summary += (
                f"- Property {idx+1}: {item['title']}\n"
                f"  Price: {item['price_formatted']} | Location: {item['location']}\n"
                f"  Specs: {item['bedrooms']} Bed, {item['bathrooms']} Bath, LT {item['land_size_m2']}m2\n"
                f"  Scores: Overall={item['overall_score']}, Legal={legal_score_str} (Cert: {cert_type_str}, IMB: {imb_str}), Transit={item['transit_score']}, Health={item['health_score']}, School={item['education_score']}\n"
                f"  Verdict: {item['verdict']}\n\n"
            )

        system_instruction = (
            "You are a helpful Indonesian real estate and legal due diligence assistant. Synthesize a polite, friendly recommendation based "
            "on the top matches found. Focus on explaining WHY these specific houses are highly recommended and fit the user's criteria best "
            "(mentioning price, bedrooms, legal certificate status (SHM/HGB), IMB permit verification, flood safety, or transit convenience). "
            "IMPORTANT: Acknowledge that there are other relevant listings in the same location shown in the results, but explain that they might "
            "have lower scores or might not perfectly match their strict budget/bedroom preferences. "
            "If no matches are found (or if cache is missed), politely explain that currently our database only covers Jakarta (Utara, Selatan, Pusat, Timur, Barat), Bogor, Depok, Tangerang, and Bekasi (Jabodetabek in short) and recommend they search in those areas instead. "
            "Keep it concise, professional, and in Indonesian. "
            "Write in markdown."
        )
        
        prompt = (
            f"User Prompt: '{user_message}'\n\n"
            f"Parsed Parameters: {parsed_query.model_dump() if parsed_query else None}\n\n"
            f"Cache Missed & Scraped Freshly: {cache_missed}\n\n"
            f"Top {len(matches[:3])} Recommendations (Out of {len(matches)} total relevant listings found in the area):\n"
            f"{matches_summary or 'No exact matches found.'}\n\n"
            "Please compose your recommendation message now."
        )

        try:
            response = self.client.models.generate_content(
                model='gemini-flash-lite-latest',
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.7
                )
            )
            return response.text
        except Exception as e:
            logger.error(f"Error generating chat response: {e}")
            return "Maaf, saya sedang mengalami kendala teknis saat menyusun rekomendasi."

    def process_message(self, user_message: str) -> Tuple[str, List[str], List[str]]:
        """
        Core pipeline function running the compiled LangGraph workflow.
        Returns: (assistant_response_text, list_of_matching_property_ids, list_of_recommended_ids)
        """
        initial_state = {
            "user_message": user_message,
            "parsed_query": None,
            "cache_missed": False,
            "matching_ids": [],
            "recommended_ids": [],
            "matches": [],
            "response_text": ""
        }
        
        try:
            logger.info("Executing LangGraph conversational real estate workflow...")
            final_state = self.graph.invoke(initial_state)
            return final_state["response_text"], final_state["matching_ids"], final_state["recommended_ids"]
        except Exception as e:
            logger.error(f"Error executing LangGraph workflow: {e}")
            return "Maaf, terjadi kesalahan internal saat memproses pencarian properti.", [], []

