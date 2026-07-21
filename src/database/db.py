import os
import sqlite3
import logging

logger = logging.getLogger(__name__)

# Resolve path to house_finder.db inside the project root directory
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "house_finder.db"))

def get_db_connection() -> sqlite3.Connection:
    """
    Establishes and returns an SQLite connection.
    Enforces foreign keys support.
    """
    conn = sqlite3.connect(DB_PATH, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def initialize_database():
    """
    Creates tables and indices if they do not exist.
    """
    logger.info(f"Initializing SQLite database at: {DB_PATH}")
    
    # Ensure directory exists (should exist already)
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Enable WAL mode for better concurrent read/write performance
        cursor.execute("PRAGMA journal_mode = WAL;")
        
        # 1. Create Listings table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS listings (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            price_formatted TEXT NOT NULL,
            price_numeric INTEGER,
            location TEXT NOT NULL,
            property_type TEXT NOT NULL,
            land_size_m2 REAL,
            building_size_m2 REAL,
            bedrooms INTEGER,
            bathrooms INTEGER,
            url TEXT UNIQUE NOT NULL,
            image_url TEXT,
            agent_name TEXT,
            agency_name TEXT,
            description TEXT,
            latitude REAL,
            longitude REAL,
            certificate TEXT,
            electricity_watts INTEGER,
            carports INTEGER,
            floors INTEGER,
            furnishing TEXT,
            completion_year INTEGER,
            updated_at TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        
        # 2. Create Nearby Places table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS nearby_places (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id TEXT NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            distance_meters REAL NOT NULL,
            FOREIGN KEY (listing_id) REFERENCES listings (id) ON DELETE CASCADE
        );
        """)
        
        # 3. Create Environment Reports table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS environment_reports (
            listing_id TEXT PRIMARY KEY,
            transit_score REAL NOT NULL,
            education_score REAL NOT NULL,
            health_score REAL NOT NULL,
            shopping_score REAL NOT NULL,
            flood_score REAL NOT NULL,
            flood_confidence TEXT NOT NULL,
            legal_score REAL DEFAULT 5.0,
            certificate_type TEXT DEFAULT 'SHM',
            certificate_score REAL DEFAULT 5.0,
            imb_pbg_verified INTEGER DEFAULT 0,
            legal_risk_flags TEXT DEFAULT '[]',
            legal_verdict TEXT DEFAULT '',
            overall_score REAL NOT NULL,
            verdict TEXT NOT NULL,
            FOREIGN KEY (listing_id) REFERENCES listings (id) ON DELETE CASCADE
        );
        """)
        
        # Safe migration check for existing databases
        cursor.execute("PRAGMA table_info(environment_reports);")
        columns = [col[1] for col in cursor.fetchall()]
        if "legal_score" not in columns:
            cursor.execute("ALTER TABLE environment_reports ADD COLUMN legal_score REAL DEFAULT 5.0;")
            cursor.execute("ALTER TABLE environment_reports ADD COLUMN certificate_type TEXT DEFAULT 'SHM';")
            cursor.execute("ALTER TABLE environment_reports ADD COLUMN certificate_score REAL DEFAULT 5.0;")
            cursor.execute("ALTER TABLE environment_reports ADD COLUMN imb_pbg_verified INTEGER DEFAULT 0;")
            cursor.execute("ALTER TABLE environment_reports ADD COLUMN legal_risk_flags TEXT DEFAULT '[]';")
            cursor.execute("ALTER TABLE environment_reports ADD COLUMN legal_verdict TEXT DEFAULT '';")
        
        # 4. Create indices for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_listings_price ON listings(price_numeric);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_listings_location ON listings(location);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_nearby_places_listing ON nearby_places(listing_id);")
        
        conn.commit()
        logger.info("Database schema initialized successfully.")
    except Exception as e:
        conn.rollback()
        logger.error(f"Error initializing database: {e}")
        raise e
    finally:
        conn.close()

if __name__ == "__main__":
    # Setup standard console logging for direct run test
    logging.basicConfig(level=logging.INFO)
    initialize_database()
