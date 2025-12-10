import os
import sys
import json
import requests
import sqlite3
from typing import Any, Dict, List

# --- Configuration ---
API_KEY = os.getenv("CWA_API_KEY", "CWA-1FFDDAEC-161F-46A3-BE71-93C32C52829F")
DATASET_ID = os.getenv("CWA_DATASET_ID", "F-A0010-001")
BASE_URL = "https://opendata.cwa.gov.tw/fileapi/v1/opendataapi"
SKIP_SSL_VERIFY = os.getenv("CWA_SKIP_SSL_VERIFY", "true").lower() in {"1", "true", "yes"}
DB_NAME = "data.db"

def build_url() -> str:
    """Builds the URL for the CWA API."""
    return f"{BASE_URL}/{DATASET_ID}"

def fetch_raw_data() -> Dict[str, Any]:
    """Fetches raw JSON data from the CWA API."""
    url = build_url()
    params = {
        "Authorization": API_KEY,
        "downloadType": "WEB",
        "format": "JSON",
    }

    print(f"[INFO] Fetching URL: {url}", file=sys.stderr)
    print(f"[INFO] Params: {params}", file=sys.stderr)
    print(f"[INFO] SKIP_SSL_VERIFY = {SKIP_SSL_VERIFY}", file=sys.stderr)

    verify_option = not SKIP_SSL_VERIFY

    if not verify_option:
        print("[WARN] SSL verification is DISABLED for this request.", file=sys.stderr)

    try:
        resp = requests.get(url, params=params, timeout=20, verify=verify_option)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Failed to fetch data: {e}", file=sys.stderr)
        sys.exit(1)

def parse_weather_data(raw_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parses raw CWA JSON data to extract daily weather information."""
    parsed_data = []
    try:
        locations_data = raw_data['cwaopendata']['resources']['resource']['data']['agrWeatherForecasts']['weatherForecasts']['location']

        for location_entry in locations_data:
            location_name = location_entry.get('locationName')
            if not location_name:
                continue

            weather_elements = location_entry.get('weatherElements', {})
            daily_wx = weather_elements.get('Wx', {}).get('daily', [])
            daily_min_t = weather_elements.get('MinT', {}).get('daily', [])
            daily_max_t = weather_elements.get('MaxT', {}).get('daily', [])

            # Create a dictionary for each weather element type for easy lookup by date
            wx_by_date = {day.get('dataDate'): day.get('weather') for day in daily_wx}
            min_t_by_date = {day.get('dataDate'): float(day.get('temperature', 0)) for day in daily_min_t}
            max_t_by_date = {day.get('dataDate'): float(day.get('temperature', 0)) for day in daily_max_t}

            # Get all unique dates from the data
            all_dates = sorted(list(set(wx_by_date.keys()) | set(min_t_by_date.keys()) | set(max_t_by_date.keys())))
            
            for date in all_dates:
                if date: # Ensure date is not None
                    parsed_data.append({
                        "location": location_name,
                        "date": date,
                        "min_temp": min_t_by_date.get(date),
                        "max_temp": max_t_by_date.get(date),
                        "description": wx_by_date.get(date, "N/A")
                    })

    except KeyError as e:
        print(f"[ERROR] Failed to parse JSON data due to missing key: {e}", file=sys.stderr)
        print("Please check the structure of the fetched JSON data. It might have changed or is different from expected.", file=sys.stderr)
        sys.exit(1)
    except (IndexError, ValueError) as e:
        print(f"[ERROR] Failed during data extraction (e.g., empty list or invalid number): {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"[ERROR] An unexpected error occurred during data parsing: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
        
    return parsed_data

def setup_database():
    """Sets up the SQLite database and creates the weather table."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS weather (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT,
            date TEXT,
            min_temp REAL,
            max_temp REAL,
            description TEXT
        );
    """)
    conn.commit()
    conn.close()
    print(f"[INFO] Database {DB_NAME} setup complete.")

def insert_data_into_db(data: List[Dict[str, Any]]):
    """Inserts parsed weather data into the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Clear existing data to avoid duplicates on successive runs
    cursor.execute("DELETE FROM weather;")
    for item in data:
        cursor.execute(
            "INSERT INTO weather (location, date, min_temp, max_temp, description) VALUES (?, ?, ?, ?, ?);",
            (item['location'], item['date'], item['min_temp'], item['max_temp'], item['description'])
        )
    conn.commit()
    conn.close()
    print(f"[INFO] Successfully inserted {len(data)} records into {DB_NAME}.")

def main():
    print("[INFO] Starting data fetching and processing...")
    raw_data = fetch_raw_data()
    # For debugging, save raw data
    with open("raw_cwa_data.json", "w", encoding="utf-8") as f:
        json.dump(raw_data, f, ensure_ascii=False, indent=2)
    print("[INFO] Raw data saved to raw_cwa_data.json")

    parsed_weather = parse_weather_data(raw_data)
    
    setup_database()
    insert_data_into_db(parsed_weather)
    print("[INFO] Data fetching and processing complete.")

if __name__ == "__main__":
    main()
