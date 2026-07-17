# 99.co Property Finder & Neighborhood Intelligence Agent

An AI-powered, multi-agent property finding system and interactive web dashboard. The application scrapes property listings from **99.co/id**, pinpoints exact geographical coordinates via geocoded trilateration, scores neighborhood environment quality (public transit, healthcare, schools, shopping, and flood safety), and exposes a conversational search assistant powered by **LangGraph** and **Google Gemini**.

---

## 🏗️ Project Architecture & Structure

```
house_finder/
├── frontend/                   # Vite + React SPA Web Application
│   ├── src/
│   │   ├── App.jsx             # Split-screen UI (Chat + Leaflet map + Scorecard drawer)
│   │   ├── index.css           # Solid dark theme styles, Leaflet overrides, neon scorebars
│   │   └── main.jsx
│   ├── index.html              # SEO metadata & document root
│   ├── package.json            # React & Leaflet dependencies
│   └── vite.config.js          # Dev server API proxy to FastAPI
├── src/
│   ├── agents/                 # Multi-Agent Intelligence System
│   │   ├── chat_agent.py       # LangGraph state graph & Gemini intent parser
│   │   ├── location_pinpointer.py # Geocoded trilateration (Hill-Climbing algorithm)
│   │   ├── amenities_agent.py  # Public services proximity & density scorer
│   │   ├── flood_agent.py      # Waterway proximity & historical flood zone risk evaluator
│   │   └── environment_coordinator.py # Aggregates sub-scores into final verdict
│   ├── database/               # Local SQLite Database
│   │   ├── db.py               # Schema setup (listings, nearby_places, environment_reports)
│   │   └── repository.py       # CRUD transaction layer & performance-indexed queries
│   ├── models/                 # Pydantic Schemas
│   │   ├── listing.py          # PropertyListingSummary & PropertyListingDetail models
│   │   └── scores.py           # AmenitiesScores, FloodSafetyScore & EnvironmentReport
│   ├── scraper/                # 99.co Playwright Scraper Engine
│   │   ├── client.py           # Headful Chromium browser context (Cloudflare Turnstile bypass)
│   │   ├── parser.py           # Direct __NEXT_DATA__ JSON hydration parser & POI extractor
│   │   └── scraper_agent.py    # High-level scraper wrapper
│   ├── index.py                # Command-line multi-agent demo script
│   ├── ingest.py               # CLI tool for city-wide property ingestion & scoring
│   └── server.py               # FastAPI backend API (`/api/chat`, `/api/properties`)
├── .env.example                # API key template
├── graph_architecture.md       # Compiled LangGraph Mermaid layout diagram
├── requirements.txt            # Python dependencies (LangGraph, FastAPI, Playwright, etc.)
└── README.md                   # Project documentation
```

---

## 🤖 Multi-Agent Pipeline Components

1. **Scraper Agent (`src/scraper/`)**: Uses Playwright in headful mode (`headless=False`) to pass Cloudflare Turnstile verification. Bypasses raw HTML DOM parsing and extracts the static `<script id="__NEXT_DATA__">` JSON hydration block directly.
2. **Location Pinpointer Agent (`src/agents/location_pinpointer.py`)**: Resolves obfuscated listing location pins using a geocoded **Hill-Climbing / Coordinate Descent** trilateration algorithm. Geocodes nearby landmark names via Geoapify and minimizes squared distance errors.
3. **Amenities Agent (`src/agents/amenities_agent.py`)**: Evaluates surrounding points of interest (POIs) using distance threshold interpolation for Transit, Healthcare, Schools, and Shopping convenience.
4. **Flood Safety Agent (`src/agents/flood_agent.py`)**: Evaluates flood risk using a multi-factor check: regional historical flood databases (Jakarta, Depok, Bogor, Bekasi, Tangerang), Geoapify Places waterway proximity within 250m, and text marketing claim cross-verification.
5. **Environment Coordinator (`src/agents/environment_coordinator.py`)**: Aggregates amenities and safety into a weighted overall 0-10 score and generates an Indonesian summary verdict.
6. **Conversational LangGraph Agent (`src/agents/chat_agent.py`)**: Manages search intent parsing (using Gemini Structured Outputs), conditional cache checks, dynamic cache-miss scraping, and database ranking queries via a stateful **LangGraph** workflow.

---

## 🚀 Setup & Installation

### Prerequisites
* [Miniconda](https://docs.anaconda.com/free/miniconda/) or Anaconda
* Node.js (v18+) & npm

### 1. Environment & Python Dependencies

1. **Activate the Conda Environment:**
   ```bash
   conda activate house-finder
   ```

2. **Install Python Packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright Browsers:**
   ```bash
   playwright install chromium
   ```

4. **Configure Environment Keys:**
   Copy `.env.example` to `.env` and fill in your API keys:
   ```env
   GEOAPIFY_API_KEY=your_geoapify_key_here
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

### 2. Frontend Dependencies

Navigate to the `frontend` directory and install npm packages:
```bash
cd frontend
npm install
```

---

## 💻 Running the Application

### Option A: Interactive Web Interface (Recommended)

1. **Start the FastAPI Backend Server (Terminal 1):**
   ```bash
   conda activate house-finder
   python -m src.server
   ```
   *The backend runs at `http://127.0.0.1:8000`.*

2. **Start the React Frontend Dev Server (Terminal 2):**
   ```bash
   cd frontend
   npm run dev
   ```
   *(On Windows PowerShell, use `cmd /c "npm run dev"` if script execution is restricted).*

3. Open **`http://localhost:5173`** in your browser to view the split-screen chat assistant, interactive Leaflet map, and neighborhood scorecard dashboard.

---

### Option B: Command Line Tools

* **Run the Pipeline Demo:**
  Executes search, details extraction, location pinpointing, and environment scoring for sample listings:
  ```bash
  python -m src.index
  ```

* **Ingest Listings into Local Database:**
  Scrapes, scores, and caches property listings for a target location:
  ```bash
  python -m src.ingest depok --limit 5 --action jual --type rumah
  ```

* **Inspect Cached Database Listings:**
  ```bash
  python -m src.ingest --query-db
  ```

---

## 🛠️ Key Design Decisions

* **Cloudflare Turnstile Evasion:** Running Playwright in headful mode (`headless=False`) lets the browser naturally pass validation challenges.
* **Direct JSON Hydration Parsing:** We extract the `<script id="__NEXT_DATA__">` block, guaranteeing clean JSON containing geographical coordinates (`location_pin`) and landmark distance arrays (`poiData`).
* **LangGraph Flow Control:** Conversational search uses explicit graph nodes and conditional router logic (`should_scrape`), keeping execution stateful, modular, and easy to inspect.
* **No-Dependency Leaflet Integration:** The React frontend controls Leaflet.js directly via reference hooks (`useRef`), avoiding wrapper package version mismatches and ensuring reliable marker rendering and pin selection.
