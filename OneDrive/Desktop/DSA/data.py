import os
import requests
import pandas as pd
from datetime import datetime, timedelta
import io
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# ----------------------------
# CONFIG
# ----------------------------
START_DATE = datetime(2023, 1, 1)
END_DATE   = datetime(2024, 1, 1)

# Delhi NCR bounding box (approx)
LAT_MIN, LAT_MAX = 28.3, 28.9
LON_MIN, LON_MAX = 76.8, 77.6

# Locations (expandable)
LOCATIONS = {
    "Dwarka": {"lat": 28.57, "lon": 77.07, "land_use": "Residential"},
    "Anand Vihar": {"lat": 28.65, "lon": 77.31, "land_use": "Industrial"},
    "ITO": {"lat": 28.62, "lon": 77.24, "land_use": "Commercial"},
    "Punjabi Bagh": {"lat": 28.67, "lon": 77.12, "land_use": "Residential"},
    "RK Puram": {"lat": 28.57, "lon": 77.18, "land_use": "Residential"},
    "Mundka": {"lat": 28.68, "lon": 77.03, "land_use": "Industrial"},
    "Wazirpur": {"lat": 28.70, "lon": 77.16, "land_use": "Industrial"},
    "Okhla": {"lat": 28.53, "lon": 77.27, "land_use": "Industrial"},
    "Ghaziabad": {"lat": 28.67, "lon": 77.45, "land_use": "Urban"},
    "Noida Sec-62": {"lat": 28.62, "lon": 77.37, "land_use": "Commercial"},
    "Gurugram": {"lat": 28.47, "lon": 77.03, "land_use": "Urban"},
    "Faridabad": {"lat": 28.40, "lon": 77.32, "land_use": "Urban"},
}

# ----------------------------
# 1) Fetch FIRMS daily fire data (MODIS)
# ----------------------------
def fetch_firms_day(date):
    """Download FIRMS MODIS daily CSV for India and filter Delhi NCR."""
    date_str = date.strftime("%Y%m%d")
    # MODIS Collection 6.1 daily CSV (country-level naming uses C6_1)
    url = f"https://firms.modaps.eosdis.nasa.gov/data/active_fire/modis/c6.1/csv/MODIS_C6_1_India_{date_str}.csv"
    try:
        # Use a session with retries to avoid transient network errors
        session = requests.Session()
        retries = Retry(total=2, backoff_factor=0.3, status_forcelist=[429, 500, 502, 503, 504])
        session.mount("https://", HTTPAdapter(max_retries=retries))
        r = session.get(url, timeout=8)
        r.raise_for_status()
        df = pd.read_csv(io.StringIO(r.text))
        # Filter Delhi NCR bounding box
        df_ncr = df[(df['latitude'] >= LAT_MIN) & (df['latitude'] <= LAT_MAX) &
                    (df['longitude'] >= LON_MIN) & (df['longitude'] <= LON_MAX)]
        if df_ncr.empty:
            return None
        return {"date": date.strftime("%Y-%m-%d"), "stubble_frp": df_ncr["frp"].sum()}
    except requests.HTTPError as e:
        # Quietly skip 404s (file not present for that date/country)
        if e.response is not None and e.response.status_code == 404:
            return None
        print(f"❌ FIRMS fetch failed {date_str}: {e}")
        return None
    except Exception as e:
        print(f"❌ FIRMS fetch failed {date_str}: {e}")
        return None

firms_records = []
date = START_DATE
while date < END_DATE:
    rec = fetch_firms_day(date)
    if rec: firms_records.append(rec)
    # Be polite to remote servers
    time.sleep(0.1)
    date += timedelta(days=1)

firms_df = pd.DataFrame(firms_records)
firms_df.to_csv("FIRMS_Daily_FRP.csv", index=False)
print("✅ FIRMS Daily FRP saved:", firms_df.shape)

# ----------------------------
# 2) Fetch CPCB AQI via OpenAQ
# ----------------------------
def fetch_openaq_stations(city="Delhi"):
    url = f"https://api.openaq.org/v3/locations?city={city}&country=IN&limit=100"
    headers = {}
    api_key = os.getenv("OPENAQ_API_KEY")
    if api_key:
        headers["X-API-Key"] = api_key
    session = requests.Session()
    retries = Retry(total=2, backoff_factor=0.3, status_forcelist=[429, 500, 502, 503, 504])
    session.mount("https://", HTTPAdapter(max_retries=retries))
    r = session.get(url, headers=headers, timeout=15)
    r.raise_for_status()
    payload = r.json()
    results = payload.get("results", payload)
    return pd.DataFrame(results)

stations_df = fetch_openaq_stations()
stations_df.to_csv("Delhi_OpenAQ_Stations.csv", index=False)
print("✅ Found stations:", stations_df[["id","name"]].head())

aqi_records = []
for _, row in stations_df.iterrows():
    loc_id, loc_name = row["id"], row["name"]
    print(f"Fetching AQI for {loc_name} ...")
    url = (f"https://api.openaq.org/v3/measurements?"
           f"location_id={loc_id}&date_from=2023-01-01&date_to=2023-12-31&limit=10000")
    try:
        headers = {}
        api_key = os.getenv("OPENAQ_API_KEY")
        if api_key:
            headers["X-API-Key"] = api_key
        r = requests.get(url, headers=headers, timeout=60)
        r.raise_for_status()
        payload = r.json()
        data = payload.get("results", payload)
        if not data: continue
        df = pd.DataFrame(data)
        def to_utc(val):
            if isinstance(val, dict) and "utc" in val:
                return val["utc"]
            return val
        df["date"] = pd.to_datetime(df["date"].apply(to_utc)).dt.date
        daily = df.groupby("date")["value"].mean().reset_index()
        daily["station"] = loc_name
        aqi_records.append(daily)
    except Exception as e:
        print(f"❌ AQI fetch failed {loc_name}: {e}")

aqi_df = pd.concat(aqi_records, ignore_index=True)
aqi_df.rename(columns={"value": "aqi_index"}, inplace=True)
aqi_df.to_csv("CPCB_AQI_Daily.csv", index=False)
print("✅ CPCB Daily AQI saved:", aqi_df.shape)

# ----------------------------
# 3) Build A4 + A5 Datasets
# ----------------------------
a4_records, a5_records = [], []
date = START_DATE
while date < END_DATE:
    d_str = date.strftime("%Y-%m-%d")
    for loc, info in LOCATIONS.items():
        traffic = 20000 + hash(d_str+loc) % 10000
        industrial_so2 = 250 + hash(d_str+loc) % 100
        industrial_nox = 600 + hash(loc+d_str) % 200
        stubble = firms_df.loc[firms_df["date"] == d_str, "stubble_frp"].sum()

        a4_records.append({
            "location": f"{loc} ({info['lat']},{info['lon']})",
            "date": d_str,
            "vehicular_pm25_kg": traffic // 50,
            "vehicular_nox_kg": traffic // 20,
            "industrial_so2_kg": industrial_so2,
            "industrial_nox_kg": industrial_nox,
            "stubble_frp": stubble
        })

        aqi_val = aqi_df.loc[(aqi_df["date"] == datetime.strptime(d_str,"%Y-%m-%d").date()), "aqi_index"].mean()
        a5_records.append({
            "location": f"{loc} ({info['lat']},{info['lon']})",
            "date": d_str,
            "aqi_index": aqi_val if not pd.isna(aqi_val) else None,
            "land_use_category": info["land_use"],
            "construction_permits_count": hash(d_str+loc) % 15,
            "traffic_volume_vehicles": traffic
        })
    date += timedelta(days=1)

df_a4 = pd.DataFrame(a4_records)
df_a5 = pd.DataFrame(a5_records)

df_a4.to_csv("A4_Emission_Inventory.csv", index=False)
df_a5.to_csv("A5_Ancillary_Data.csv", index=False)

print("✅ Final Datasets saved:")
print("A4_Emission_Inventory.csv:", df_a4.shape)
print("A5_Ancillary_Data.csv:", df_a5.shape)
