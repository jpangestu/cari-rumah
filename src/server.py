import os
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
import os
from pydantic import BaseModel
from src.database.repository import get_all_properties
from src.database.db import initialize_database
from src.agents.chat_agent import ChatAgent

app = FastAPI(title="99.co Property Environment Finder API")

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure database is initialized before starting the server
initialize_database()

# Initialize Chat Agent for conversational search
chat_agent = ChatAgent()

class ChatRequest(BaseModel):
    message: str

@app.post("/api/chat")
def handle_chat_message(req: ChatRequest):
    """
    Receives user chat prompt, extracts filters, resolves matches,
    scrapes on cache misses, and returns recommendation response.
    """
    response_text, matching_ids, recommended_ids = chat_agent.process_message(req.message)
    return {
        "response_text": response_text,
        "matching_ids": matching_ids,
        "recommended_ids": recommended_ids
    }


@app.get("/api/properties")
def get_properties(skip: int = 0, limit: int = 1000):
    """
    Returns all cached property listings joined with their coordinates and environment scorecards.
    Supports pagination via skip and limit.
    """
    raw_properties = get_all_properties(limit=limit, offset=skip)
    properties_json = []
    
    for detail, report in raw_properties:
        properties_json.append({
            "id": detail.id,
            "title": detail.title,
            "price_formatted": detail.price_formatted,
            "price_numeric": detail.price_numeric,
            "location": detail.location,
            "property_type": detail.property_type,
            "land_size_m2": detail.land_size_m2,
            "building_size_m2": detail.building_size_m2,
            "bedrooms": detail.bedrooms,
            "bathrooms": detail.bathrooms,
            "url": detail.url,
            "image_url": detail.image_url,
            "agent_name": detail.agent_name,
            "agency_name": detail.agency_name,
            "description": detail.description,
            "latitude": detail.latitude,
            "longitude": detail.longitude,
            "certificate": detail.certificate,
            "electricity_watts": detail.electricity_watts,
            "carports": detail.carports,
            "floors": detail.floors,
            "furnishing": detail.furnishing,
            "completion_year": detail.completion_year,
            "updated_at": detail.updated_at,
            "nearby_places": [
                {
                    "name": poi.name,
                    "category": poi.category,
                    "distance_meters": poi.distance_meters
                } for poi in detail.nearby_places
            ],
            "scores": {
                "transit_score": report.amenities.transit_score,
                "education_score": report.amenities.education_score,
                "health_score": report.amenities.health_score,
                "shopping_score": report.amenities.shopping_score,
                "flood_score": report.safety.flood_score,
                "flood_confidence": report.safety.confidence,
                "legal_score": report.legal.legal_score if report.legal else 5.0,
                "certificate_type": report.legal.certificate_type if report.legal else (detail.certificate or "Unknown"),
                "certificate_score": report.legal.certificate_score if report.legal else 5.0,
                "imb_pbg_verified": report.legal.imb_pbg_verified if report.legal else False,
                "legal_risk_flags": report.legal.risk_flags if report.legal else [],
                "legal_verdict": report.legal.legal_verdict if report.legal else "",
                "overall_score": report.overall_score,
                "verdict": report.verdict
            }
        })
        
    return properties_json

@app.get("/")
def get_root():
    """
    Diagnostic root endpoint returning service status and available routes.
    """
    return {
        "status": "online",
        "service": "99.co Property Environment Finder & Neighborhood Intelligence API",
        "endpoints": {
            "GET /": "Service status & API details",
            "GET /api/properties": "Returns all cached listings with coordinates and environment scorecards",
            "POST /api/chat": "Conversational search route forwarding queries to Gemini agent router"
        }
    }

# Serve built frontend static files (placed AFTER all /api routes)
frontend_dist = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")

if os.path.isdir(frontend_dist):
    app.mount(
        "/assets",
        StaticFiles(directory=os.path.join(frontend_dist, "assets")),
        name="assets"
    )

    @app.get("/{full_path:path}")
    def serve_frontend(full_path: str):
        # 1. Check if an explicit static file exists in dist/ (e.g., favicon.ico, logo.png)
        file_path = os.path.join(frontend_dist, full_path)
        if full_path and os.path.isfile(file_path):
            return FileResponse(file_path)

        # 2. Fallback to index.html for React Router client-side routes
        index_path = os.path.join(frontend_dist, "index.html")
        if os.path.isfile(index_path):
            with open(index_path, "r", encoding="utf-8") as f:
                return HTMLResponse(content=f.read())

        return HTMLResponse("Frontend not built yet", status_code=404)

if __name__ == "__main__":
    uvicorn.run("src.server:app", host="127.0.0.1", port=8000, reload=True)
