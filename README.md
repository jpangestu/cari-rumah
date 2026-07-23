# Cari Rumah

An AI-powered, multi-agent property finding system and interactive web dashboard. The application scrapes property listings from **99.co/id**, pinpoints exact geographical coordinates via geocoded trilateration, scores neighborhood environment quality (public transit, healthcare, schools, shopping, and flood safety), performs automated legal due diligence (certificate types, IMB/PBG permits, and risk red flags), and exposes a conversational search assistant powered by **LangGraph** and **Google Gemini**.

---

## 🏗️ Project Architecture & Structure

```
house_finder/
├── frontend/                   # Vite + React SPA Web Application
│   ├── src/
│   │   ├── components/         # Modular UI components (chat, map, sidebar, drawer, layout)
│   │   ├── hooks/              # Custom state hooks (useChat, useMap, useProperties)
│   │   ├── App.jsx             # Main Application Root
│   │   ├── index.css           # Solid dark theme styles, Leaflet overrides, neon scorebars & badges
│   │   └── main.jsx
│   ├── index.html              # SEO metadata & document root
│   ├── package.json            # React & Leaflet dependencies
│   └── vite.config.js          # Dev server API proxy to FastAPI
├── src/
│   ├── agents/                 # Multi-Agent Intelligence System
│   │   ├── chat_agent.py       # LangGraph state graph, Gemini intent parser & legal ranking query engine
│   │   ├── location_pinpointer.py # Geocoded trilateration (Hill-Climbing algorithm)
│   │   ├── amenities_agent.py  # Public services proximity & density scorer
│   │   ├── flood_agent.py      # Waterway proximity & historical flood zone risk evaluator
│   │   ├── legal_agent.py      # Certificate classification, IMB/PBG permit check & legal red flag scanner
│   │   └── environment_coordinator.py # Aggregates amenities, safety, and legal sub-scores into final verdict
│   ├── database/               # Local SQLite Database
│   │   ├── db.py               # Schema setup & PRAGMA migrations (listings, nearby_places, environment_reports)
│   │   └── repository.py       # CRUD transaction layer, JSON serialization & indexed queries
│   ├── models/                 # Pydantic Schemas
│   │   ├── listing.py          # PropertyListingSummary & PropertyListingDetail models
│   │   └── scores.py           # AmenitiesScores, FloodSafetyScore, LegalScore & EnvironmentReport
│   ├── scraper/                # 99.co Playwright Scraper Engine
│   │   ├── client.py           # Headful Chromium browser context (Cloudflare Turnstile bypass)
│   │   ├── parser.py           # Direct __NEXT_DATA__ JSON hydration parser, POI & CDN image extractor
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

1. **Scraper Agent (`src/scraper/`)**: Uses Playwright in optimized headless mode (`headless=True`) to pass Cloudflare Turnstile verification efficiently. Bypasses raw HTML DOM parsing and extracts the static `<script id="__NEXT_DATA__">` JSON hydration block directly, parsing nested CDN image URLs (`media_info`) and POIs.
2. **Location Pinpointer Agent (`src/agents/location_pinpointer.py`)**: Resolves obfuscated listing location pins using a geocoded **Hill-Climbing / Coordinate Descent** trilateration algorithm. Geocodes nearby landmark names via Geoapify and minimizes squared distance errors.
3. **Amenities Agent (`src/agents/amenities_agent.py`)**: Evaluates surrounding points of interest (POIs) using distance threshold interpolation for Transit, Healthcare, Schools, and Shopping convenience.
4. **Flood Safety Agent (`src/agents/flood_agent.py`)**: Evaluates flood risk using a multi-factor check: regional historical flood databases (Jakarta, Depok, Bogor, Bekasi, Tangerang), Geoapify Places waterway proximity within 250m, and text marketing claim cross-verification.
5. **Legal Due Diligence Agent (`src/agents/legal_agent.py`)**: Performs automated legal due diligence:
   - **Certificate Classification**: Distinguishes **SHM** (10.0/10), **HGB** (7.5/10), **Strata Title** (8.0/10), **PPJB** (5.0/10), **AJB** (4.0/10), and **Girik/Letter C** (2.0/10).
   - **Building License Verification**: Checks for explicit mentions of **IMB** or **PBG** permits.
   - **Legal Red Flag Scanner**: Scans for legal risks including bank auctions (`lelang`, `kpknl`), inheritance disputes (`sengketa waris`), unofficial credit transfers (`over kredit`), and zoning restrictions (`jalur hijau`, `sempadan`).
6. **Environment Coordinator (`src/agents/environment_coordinator.py`)**: Aggregates amenities, safety, and legal ratings into a weighted 0-10 overall score (Legal 25%, Flood 20%, Transit 20%, Healthcare 15%, Education 10%, Shopping 10%) and generates an Indonesian summary verdict.
7. **Conversational LangGraph Agent (`src/agents/chat_agent.py`)**: Manages search intent parsing (using Gemini Structured Outputs with `require_shm`, `require_imb`, and `prioritize_legal` fields), cache checks, and SQL ranking queries via a stateful **LangGraph** workflow. (Optimized as a retrieval agent for low-memory Render deployments using a pre-populated SQLite DB).

---

## 🎨 Interactive Dashboard & Due Diligence UI

The split-screen React dashboard (`frontend/src/App.jsx`) includes:

- **Interactive Leaflet Map**: Displays property markers with neon pulses for agent recommendations.
- **Legal Scorecard Drawer**:
  - **Purple Legal Progress Bar** (`legal_score`).
  - **Color-Coded Certificate Badges**: `SHM` (emerald green), `HGB`/`Strata` (blue), `AJB`/`Girik` (amber/red).
  - **Building Permit Badges**: `✓ IMB/PBG Verified` vs `⚠ IMB Belum Tercantum`.
  - **Bank KPR Eligibility**: `🏦 KPR Bank Eligible` vs `⚠️ Cash Only / Non-KPR`.
  - **Catatan Perhatian Legal**: Highlighted warning box for red-flag risks.
  - **Checklist Verifikasi Legal Pembeli**: Step-by-step buyer action guide for BPN certificate validation.
- **Flood Safety Scorecard Drawer**:
  - Waterway proximity indicators (`<250m` canal/river checks).
  - Historical Jabodetabek flood zone assessment.
  - **Panduan Cek Lapangan Bebas Banjir**: Action guide for inspecting street elevations and local drainage.

---

## 🚀 Setup & Installation

### Prerequisites

- [Miniconda](https://docs.anaconda.com/free/miniconda/) or Anaconda
- Node.js (v18+) & npm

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

   _The backend runs at `http://127.0.0.1:8000`._

2. **Start the React Frontend Dev Server (Terminal 2):**

   ```bash
   cd frontend
   npm run dev
   ```

3. Open **`http://localhost:5173`** in your browser to view the split-screen chat assistant, interactive Leaflet map, and legal & neighborhood scorecard dashboard.

---

### Option B: Command Line Tools

- **Run the Pipeline Demo:**
  Executes search, details extraction, location pinpointing, flood, and legal scoring for sample listings:

  ```bash
  python -m src.index
  ```

- **Ingest Listings into Local Database:**
  Scrapes, scores, and caches property listings for a target location:

  ```bash
  python -m src.ingest depok --limit 10 --action jual --type rumah
  ```

- **Inspect Cached Database Listings:**
  ```bash
  python -m src.ingest --query-db
  ```

---

## 🛠️ Key Design Decisions

- **Cloudflare Turnstile Evasion:** Running Playwright in optimized headless mode with specific flags (`--disable-blink-features=AutomationControlled`, etc.) allows the browser to bypass validation challenges naturally while minimizing memory footprint.
- **Direct JSON Hydration & Media Parsing:** We extract the `<script id="__NEXT_DATA__">` block, parsing nested `media_info` image URLs, coordinates (`location_pin`), and landmark distance arrays (`poiData`).
- **LangGraph Flow Control:** Conversational search uses explicit graph nodes, keeping execution stateful, modular, and easy to inspect. It relies on a pre-populated SQLite DB cache to run efficiently within free-tier limits.
- **No-Dependency Leaflet Integration:** The React frontend controls Leaflet.js directly via reference hooks (`useRef`), ensuring reliable marker rendering, neon pulses, and pin selection.
