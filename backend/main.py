from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List
import psycopg2
from psycopg2 import pool
import logging
import pandas as pd
import io
import re
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Add CORS middleware to allow requests from the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT"),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}

# Create a connection pool
try:
    connection_pool = psycopg2.pool.SimpleConnectionPool(
        1,  # minconn
        10,  # maxconn
        **DB_CONFIG
    )
    if connection_pool:
        logger.info("Database connection pool created successfully")
except Exception as e:
    logger.error(f"Error creating connection pool: {e}")
    connection_pool = None


# Pydantic models
class UserCreate(BaseModel):
    name: str
    user_name: str
    upn_id: str
    locations: List[str]


class UserResponse(BaseModel):
    success: bool
    message: str
    rows_created: int = 0


# Database helper functions
def get_db_connection():
    """Get a connection from the pool"""
    if connection_pool:
        return connection_pool.getconn()
    else:
        # Fallback to direct connection if pool fails
        return psycopg2.connect(**DB_CONFIG)


def release_db_connection(conn):
    """Release connection back to the pool"""
    if connection_pool:
        connection_pool.putconn(conn)
    else:
        conn.close()


# Table configuration
SCHEMA_NAME = "spotfire_reports_dev"
TABLE_NAME = "predictionreportuser_mst"
FULL_TABLE_NAME = f"{SCHEMA_NAME}.{TABLE_NAME}"


def ensure_is_active_column(conn):
    """Add is_active column to the table if it doesn't exist"""
    try:
        # Check if column exists and get its data type
        check_query = f"""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_schema = %s 
        AND table_name = %s 
        AND column_name = 'is_active'
        """
        
        with conn.cursor() as cursor:
            cursor.execute(check_query, (SCHEMA_NAME, TABLE_NAME))
            result = cursor.fetchone()
            
            if not result:
                # Column doesn't exist, add it
                logger.info(f"Adding is_active column to {FULL_TABLE_NAME}")
                alter_query = f"""
                ALTER TABLE {FULL_TABLE_NAME} 
                ADD COLUMN is_active INTEGER DEFAULT 1
                """
                cursor.execute(alter_query)
                conn.commit()
                logger.info("is_active column added successfully")
            else:
                column_name, data_type = result
                logger.info(f"is_active column already exists with type: {data_type}")
                
                # If it's a boolean column, we need to migrate to integer
                if data_type.lower() in ('boolean', 'bool'):
                    logger.info("Migrating boolean column to integer...")
                    try:
                        # Rename old column
                        cursor.execute(f"""
                        ALTER TABLE {FULL_TABLE_NAME} 
                        RENAME COLUMN is_active TO is_active_old
                        """)
                        
                        # Add new integer column
                        cursor.execute(f"""
                        ALTER TABLE {FULL_TABLE_NAME} 
                        ADD COLUMN is_active INTEGER DEFAULT 1
                        """)
                        
                        # Copy data: TRUE -> 1, FALSE -> 0, NULL -> 1
                        cursor.execute(f"""
                        UPDATE {FULL_TABLE_NAME}
                        SET is_active = CASE 
                            WHEN is_active_old = TRUE THEN 1
                            WHEN is_active_old = FALSE THEN 0
                            ELSE 1
                        END
                        """)
                        
                        # Drop old column
                        cursor.execute(f"""
                        ALTER TABLE {FULL_TABLE_NAME} 
                        DROP COLUMN is_active_old
                        """)
                        
                        conn.commit()
                        logger.info("Successfully migrated boolean column to integer")
                    except Exception as migration_error:
                        logger.error(f"Migration failed: {migration_error}")
                        conn.rollback()
                        raise
    except Exception as e:
        logger.error(f"Error ensuring is_active column: {e}")
        conn.rollback()
        # Don't raise - allow app to continue even if column creation fails


# Standard location names mapping (lowercase -> proper case)
STANDARD_LOCATIONS = {
    'atl jnpt': 'ATL JNPT',
    'atl mundra': 'ATL Mundra',
    'speedy jnpt': 'Speedy JNPT',
    'speedy mundra': 'Speedy Mundra',
    'dadri': 'Dadri',
    'kolkata': 'Kolkata',
    'chennai': 'Chennai'
}


def normalize_location_name(location):
    """
    Normalize location name to standard format, handling case variations.
    Returns the standardized location name or the original if not found in mapping.
    """
    if not location:
        return location
    
    # Convert to lowercase for comparison
    location_lower = location.strip().lower()
    
    # Check if it matches a standard location
    if location_lower in STANDARD_LOCATIONS:
        return STANDARD_LOCATIONS[location_lower]
    
    # If not found in mapping, return title case version
    # This handles unknown locations gracefully
    return location.strip().title()


def parse_locations(location_string):
    """
    Parse location string that may contain multiple locations separated by various delimiters.
    Supports: commas, semicolons, hyphens, pipes, forward slashes
    Normalizes location names to standard format (handles case variations)
    Returns: List of cleaned and normalized location strings
    """
    if not location_string or pd.isna(location_string):
        return []
    
    # Convert to string and strip whitespace
    location_str = str(location_string).strip()
    
    # Split by common delimiters: comma, semicolon, pipe, forward slash
    # But be careful with hyphens as they might be part of location names (e.g., "ATL-JNPT")
    # So we only split on hyphen if it's surrounded by spaces
    locations = re.split(r'[,;|/]|\s+-\s+', location_str)
    
    # Clean, normalize, and filter empty strings
    cleaned_locations = []
    for loc in locations:
        loc = loc.strip()
        if loc:  # Only add non-empty locations
            normalized_loc = normalize_location_name(loc)
            cleaned_locations.append(normalized_loc)
    
    return cleaned_locations


# Initialize is_active column on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database schema on startup"""
    conn = None
    try:
        conn = get_db_connection()
        ensure_is_active_column(conn)
        logger.info("Database initialization completed")
    except Exception as e:
        logger.error(f"Error during startup initialization: {e}")
    finally:
        if conn:
            release_db_connection(conn)


# API Routes
@app.get("/")
async def read_root():
    """Serve the index.html file"""
    return FileResponse("../index.html")


@app.post("/api/create-user", response_model=UserResponse)
async def create_user(user: UserCreate):
    """
    Create user entries for all selected locations.
    Each location creates a separate row in the database.
    """
    conn = None
    try:
        # Validate input
        if not user.name or not user.user_name or not user.upn_id:
            raise HTTPException(status_code=400, detail="Name, User Name, and UPN ID are required")
        
        if not user.locations or len(user.locations) == 0:
            raise HTTPException(status_code=400, detail="At least one location must be selected")
        
        # Get database connection
        conn = get_db_connection()
        
        # Check for existing active users with the same details
        check_query = f"""
        SELECT location
        FROM {FULL_TABLE_NAME}
        WHERE name = %s AND user_name = %s AND upn_id = %s AND location = ANY(%s) AND is_active = 1
        """
        
        existing_locations = []
        with conn.cursor() as cursor:
            cursor.execute(check_query, (user.name, user.user_name, user.upn_id, user.locations))
            existing_locations = [row[0] for row in cursor.fetchall()]
        
        # If any location already has an active user, reject the request
        if existing_locations:
            locations_str = ", ".join(existing_locations)
            raise HTTPException(
                status_code=409, 
                detail=f"User already exists for location(s): {locations_str}. Cannot create duplicate users."
            )
        
        # Insert query using existing table with is_active column
        insert_query = f"""
        INSERT INTO {FULL_TABLE_NAME} (name, user_name, upn_id, location, is_active)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        # Insert one row for each location
        rows_created = 0
        with conn.cursor() as cursor:
            for location in user.locations:
                cursor.execute(
                    insert_query,
                    (user.name, user.user_name, user.upn_id, location, 1)
                )
                rows_created += 1
            
            # Commit all inserts
            conn.commit()
        
        logger.info(f"Created {rows_created} user entries for {user.name} (UPN: {user.upn_id})")
        
        return UserResponse(
            success=True,
            message=f"User created successfully with {rows_created} location(s)",
            rows_created=rows_created
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    
    finally:
        if conn:
            release_db_connection(conn)


@app.get("/api/users")
async def get_users():
    """Get all active users"""
    conn = None
    try:
        conn = get_db_connection()
        
        query = f"""
        SELECT name, user_name, upn_id, location, is_active
        FROM {FULL_TABLE_NAME}
        ORDER BY name, location
        """
        
        with conn.cursor() as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()
            
            users = []
            for row in rows:
                users.append({
                    "name": row[0],
                    "user_name": row[1],
                    "upn_id": row[2],
                    "location": row[3],
                    "is_active": row[4]
                })
        
        return {"success": True, "users": users}
    
    except Exception as e:
        logger.error(f"Error fetching users: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    
    finally:
        if conn:
            release_db_connection(conn)


@app.delete("/api/delete-user")
async def delete_user(name: str, user_name: str, upn_id: str, location: str):
    """Deactivate a specific user entry (soft delete)"""
    conn = None
    try:
        conn = get_db_connection()
        
        # Soft delete - set is_active to 0
        update_query = f"""
        UPDATE {FULL_TABLE_NAME}
        SET is_active = 0
        WHERE name = %s AND user_name = %s AND upn_id = %s AND location = %s
        """
        
        with conn.cursor() as cursor:
            logger.info(f"Attempting to deactivate user: {name} ({upn_id}) at {location}")
            cursor.execute(update_query, (name, user_name, upn_id, location))
            updated_count = cursor.rowcount
            conn.commit()
            logger.info(f"Rows updated: {updated_count}")
        
        if updated_count > 0:
            logger.info(f"Successfully deactivated user: {name} ({upn_id}) at {location}")
            return {"success": True, "message": "User deactivated successfully"}
        else:
            logger.warning(f"User not found: {name} ({upn_id}) at {location}")
            return {"success": False, "message": "User not found"}
    
    except Exception as e:
        logger.error(f"Error deactivating user: {e}")
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    
    finally:
        if conn:
            release_db_connection(conn)


@app.put("/api/activate-user")
async def activate_user(name: str, user_name: str, upn_id: str, location: str):
    """Activate a specific user entry (reactivate from soft delete)"""
    conn = None
    try:
        conn = get_db_connection()
        
        # Activate - set is_active to 1
        update_query = f"""
        UPDATE {FULL_TABLE_NAME}
        SET is_active = 1
        WHERE name = %s AND user_name = %s AND upn_id = %s AND location = %s
        """
        
        with conn.cursor() as cursor:
            cursor.execute(update_query, (name, user_name, upn_id, location))
            updated_count = cursor.rowcount
            conn.commit()
        
        if updated_count > 0:
            logger.info(f"Activated user: {name} ({upn_id}) at {location}")
            return {"success": True, "message": "User activated successfully"}
        else:
            return {"success": False, "message": "User not found"}
    
    except Exception as e:
        logger.error(f"Error activating user: {e}")
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    
    finally:
        if conn:
            release_db_connection(conn)


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        release_db_connection(conn)
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}


@app.post("/api/upload-excel")
async def upload_excel(file: UploadFile = File(...)):
    """
    Upload Excel file and create users.
    Validates that Excel columns match database fields exactly.
    Expected columns: name, user_name, upn_id, location
    """
    conn = None
    try:
        # Validate file type
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(
                status_code=400, 
                detail="Invalid file format. Only Excel files (.xlsx, .xls) are allowed."
            )
        
        # Read Excel file
        contents = await file.read()
        try:
            df = pd.read_excel(io.BytesIO(contents))
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to read Excel file. Please ensure it's a valid Excel file. Error: {str(e)}"
            )
        
        # Define required database fields (exact match required)
        required_fields = {'name', 'user_name', 'upn_id', 'location'}
        
        # Get Excel columns (case-sensitive)
        excel_columns = set(df.columns.tolist())
        
        # Check for exact match
        if excel_columns != required_fields:
            missing_fields = required_fields - excel_columns
            extra_fields = excel_columns - required_fields
            
            error_messages = []
            if missing_fields:
                error_messages.append(f"Missing required columns: {', '.join(sorted(missing_fields))}")
            if extra_fields:
                error_messages.append(f"Extra columns found: {', '.join(sorted(extra_fields))}")
            
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Column mismatch",
                    "message": "Excel columns must match database fields exactly.",
                    "required_columns": sorted(list(required_fields)),
                    "found_columns": sorted(list(excel_columns)),
                    "issues": error_messages
                }
            )
        
        # Check for empty dataframe
        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="Excel file is empty. Please add user data."
            )
        
        # Remove rows with all NaN values
        df = df.dropna(how='all')
        
        # Validate that required fields are not empty
        for col in required_fields:
            if df[col].isna().any():
                empty_rows = df[df[col].isna()].index.tolist()
                raise HTTPException(
                    status_code=400,
                    detail=f"Column '{col}' has empty values in rows: {[r+2 for r in empty_rows]} (Excel row numbers)"
                )
        
        # Convert DataFrame to list of user records
        conn = get_db_connection()
        rows_created = 0
        rows_skipped = 0
        duplicate_entries = []
        
        # Check for existing active users
        check_query = f"""
        SELECT name, user_name, upn_id, location
        FROM {FULL_TABLE_NAME}
        WHERE name = %s AND user_name = %s AND upn_id = %s AND location = %s AND is_active = 1
        """
        
        insert_query = f"""
        INSERT INTO {FULL_TABLE_NAME} (name, user_name, upn_id, location, is_active)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        with conn.cursor() as cursor:
            for idx, row in df.iterrows():
                name = str(row['name']).strip()
                user_name = str(row['user_name']).strip()
                upn_id = str(row['upn_id']).strip()
                location_string = str(row['location']).strip()
                
                # Parse multiple locations from the location field
                locations = parse_locations(location_string)
                
                if not locations:
                    logger.warning(f"No valid locations found for user {name} in row {idx+2}")
                    continue
                
                # Create a row for each location
                for location in locations:
                    # Check if user already exists for this specific location
                    cursor.execute(check_query, (name, user_name, upn_id, location))
                    existing = cursor.fetchone()
                    
                    if existing:
                        rows_skipped += 1
                        duplicate_entries.append(f"{name} - {location}")
                    else:
                        cursor.execute(insert_query, (name, user_name, upn_id, location, 1))
                        rows_created += 1
                        logger.info(f"Created user entry: {name} ({upn_id}) at {location}")
            
            # Commit all inserts
            conn.commit()
        
        logger.info(f"Excel upload completed: {rows_created} users created, {rows_skipped} skipped (duplicates)")
        
        response_message = f"Successfully created {rows_created} user(s)."
        if rows_skipped > 0:
            response_message += f" Skipped {rows_skipped} duplicate(s): {', '.join(duplicate_entries[:5])}"
            if len(duplicate_entries) > 5:
                response_message += f" and {len(duplicate_entries) - 5} more..."
        
        return {
            "success": True,
            "message": response_message,
            "rows_created": rows_created,
            "rows_skipped": rows_skipped,
            "duplicate_entries": duplicate_entries if rows_skipped > 0 else []
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading Excel file: {e}")
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")

    finally:
        if conn:
            release_db_connection(conn)


# Mount static files (optional, for serving static assets)
# app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8080, reload=True)