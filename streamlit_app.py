import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import os
import sys
import json
import requests
from typing import Any, Dict, List

# --- Configuration (moved from data_fetcher.py) ---
API_KEY = os.getenv("CWA_API_KEY", "CWA-1FFDDAEC-161F-46A3-BE71-93C32C52829F")
DATASET_ID = os.getenv("CWA_DATASET_ID", "F-A0010-001")
BASE_URL = "https://opendata.cwa.gov.tw/fileapi/v1/opendataapi"
SKIP_SSL_VERIFY = os.getenv("CWA_SKIP_SSL_VERIFY", "true").lower() in {"1", "true", "yes"}
DB_NAME = "data.db"


# --- Data Fetching and Processing Logic (from data_fetcher.py) ---

def fetch_raw_data() -> Dict[str, Any]:
    url = f"{BASE_URL}/{DATASET_ID}"
    params = {"Authorization": API_KEY, "downloadType": "WEB", "format": "JSON"}
    
    # In a Streamlit app, printing to stderr is less visible. We can use st.info for progress.
    pass # Suppressed informational message
    
    verify_option = not SKIP_SSL_VERIFY
    if not verify_option:
        pass # Suppressed warning message

    resp = requests.get(url, params=params, timeout=20, verify=verify_option)
    resp.raise_for_status()
    pass # Suppressed informational message
    return resp.json()

def parse_weather_data(raw_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    parsed_data = []
    locations_data = raw_data['cwaopendata']['resources']['resource']['data']['agrWeatherForecasts']['weatherForecasts']['location']
    for location_entry in locations_data:
        location_name = location_entry.get('locationName')
        if not location_name: continue
        weather_elements = location_entry.get('weatherElements', {})
        daily_wx = weather_elements.get('Wx', {}).get('daily', [])
        daily_min_t = weather_elements.get('MinT', {}).get('daily', [])
        daily_max_t = weather_elements.get('MaxT', {}).get('daily', [])
        wx_by_date = {day.get('dataDate'): day.get('weather') for day in daily_wx}
        min_t_by_date = {day.get('dataDate'): float(day.get('temperature', 0)) for day in daily_min_t}
        max_t_by_date = {day.get('dataDate'): float(day.get('temperature', 0)) for day in daily_max_t}
        all_dates = sorted(list(set(wx_by_date.keys()) | set(min_t_by_date.keys()) | set(max_t_by_date.keys())))
        for date in all_dates:
            if date:
                parsed_data.append({
                    "location": location_name, "date": date,
                    "min_temp": min_t_by_date.get(date), "max_temp": max_t_by_date.get(date),
                    "description": wx_by_date.get(date, "N/A")
                })
    return parsed_data

def setup_and_insert_data(data: List[Dict[str, Any]]):
    pass # Suppressed informational message
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS weather (
            id INTEGER PRIMARY KEY AUTOINCREMENT, location TEXT, date TEXT,
            min_temp REAL, max_temp REAL, description TEXT
        );
    """)
    cursor.execute("DELETE FROM weather;")
    for item in data:
        cursor.execute(
            "INSERT INTO weather (location, date, min_temp, max_temp, description) VALUES (?, ?, ?, ?, ?);",
            (item['location'], item['date'], item['min_temp'], item['max_temp'], item['description'])
        )
    conn.commit()
    conn.close()
    pass # Suppressed informational message

@st.cache_data(ttl=86400) # Cache for 24 hours (86400 seconds)
def update_and_get_data():
    """The main function to fetch, parse, store, and return data. Cached daily."""
    try:
        raw_data = fetch_raw_data()
        parsed_data = parse_weather_data(raw_data)
        setup_and_insert_data(parsed_data)
    except Exception as e:
        st.error(f"資料更新失敗: {e}")
        # If update fails, try to read old data from DB if it exists.
        if os.path.exists(DB_NAME):
            st.warning("無法更新資料，將顯示舊的快取資料。")
        else:
            return pd.DataFrame() # Return empty if DB doesn't exist

    # Always read from the DB after an update
    conn = sqlite3.connect(DB_NAME)
    query = "SELECT location, date, min_temp, max_temp, description FROM weather ORDER BY location, date;"
    df = pd.read_sql_query(query, conn)
    conn.close()
    pass # Suppressed success message
    return df


# --- UI and Styling ---

def get_temp_color(temp):
    if temp is None: return "#808080"
    if temp >= 30: return "#d62728"
    elif temp >= 25: return "#ff7f0e"
    elif temp >= 20: return "#1f77b4"
    else: return "#003f5c"

def load_css():
    st.markdown("""
    <style>
        .stApp { background-color: #f0f2f6; color: #333; }
        .stApp p, .stApp div, .stApp span, .stApp li { color: #333; }
        .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 { color: #222; }
        .stApp label { color: #004B8F !important; font-weight: bold !important; }
        div[data-baseweb="select"] > div:first-of-type { background-color: #0072B6 !important; border-radius: 5px; }
        div[data-baseweb="select"] > div:first-of-type div, div[data-baseweb="select"] > div:first-of-type span { color: white !important; }
        .app-header { background-image: linear-gradient(to right, #004B8F, #0072B6); color: white; padding: 20px 10px; border-radius: 10px; text-align: center; margin-bottom: 20px; }
        .app-header h1 { font-size: 2.5em; margin: 0; color: white; }
        .app-header p { font-size: 1.2em; margin: 5px 0 0 0; color: white; }
        .weather-card { background-color: white; border-radius: 10px; padding: 15px; margin-bottom: 10px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); transition: transform 0.2s; border-left: 5px solid #0072B6; }
        .weather-card:hover { transform: scale(1.02); }
        .location-name { font-size: 1.5em; font-weight: bold; color: #004B8F; }
        .weather-description { font-size: 1.1em; color: #555; margin-bottom: 10px; }
        .temp-container { display: flex; justify-content: space-around; align-items: center; }
        .temp-box { text-align: center; }
        .temp-label { font-size: 0.9em; color: #888; }
        .temp-value { font-size: 2em; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

def main():
    st.set_page_config(page_title="CWA Weather Inspired UI", layout="centered")
    load_css()

    st.markdown(f'<div class="app-header"><h1>天氣預報</h1><p>資料來源：中央氣象局 (F-A0010-001)</p></div>', unsafe_allow_html=True)

    weather_df = update_and_get_data()

    if not weather_df.empty:
        st.subheader(f"今日預報 ({datetime.now().strftime('%Y-%m-%d')})")
        first_date = weather_df['date'].unique()[0]
        today_df = weather_df[weather_df['date'] == first_date]

        cols = st.columns(2)
        for index, row in today_df.iterrows():
            col = cols[index % 2]
            min_temp_color = get_temp_color(row['min_temp'])
            max_temp_color = get_temp_color(row['max_temp'])
            with col:
                st.markdown(f'<div class="weather-card"><div class="location-name">{row["location"]}</div><div class="weather-description">{row["description"]}</div><div class="temp-container"><div class="temp-box"><div class="temp-label">最低溫</div><div class="temp-value" style="color:{min_temp_color};">{row["min_temp"]}°C</div></div><div class="temp-box"><div class="temp-label">最高溫</div><div class="temp-value" style="color:{max_temp_color};">{row["max_temp"]}°C</div></div></div></div>', unsafe_allow_html=True)

        st.markdown("---")
        st.subheader("查詢各地區一週預報")
        locations = weather_df['location'].unique()
        selected_location = st.selectbox('請選擇一個地區:', locations)

        if selected_location:
            location_df = weather_df[weather_df['location'] == selected_location].copy()
            location_df.rename(columns={'date': '日期', 'min_temp': '最低溫 (°C)', 'max_temp': '最高溫 (°C)', 'description': '天氣概況'}, inplace=True)
            st.dataframe(location_df[['日期', '天氣概況', '最低溫 (°C)', '最高溫 (°C)']], use_container_width=True)

    else:
        st.error("無法載入天氣資料。請檢查網路連線或 API 狀態。")

    st.markdown("---")
    st.info("此應用程式的資料會每日自動更新。")

if __name__ == "__main__":
    main()
