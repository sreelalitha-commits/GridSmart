
import csv
import os
import random
from datetime import datetime, timedelta

random.seed(42)

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
NOW = datetime.now()


def save_csv(filename, records):
    path = os.path.join(DATA_DIR, filename)

    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)

    print(f"Created {filename}: {len(records)} records")


# ==================================================
# 1. FEEDERS
# ==================================================

feeders = []

for i in range(1, 13):
    feeder_id = f"F-{i:02d}"

    feeders.append({
        "feeder_id": feeder_id,
        "feeder_name": f"Feeder {i}",
        "location": f"Area {i}",
        "capacity_kw": 500,
        "usual_peak_load_percent": 82 if feeder_id == "F-12" else random.randint(65, 85),
        "predicted_peak_load_percent": 108 if feeder_id == "F-12" else random.randint(65, 95),
        "predicted_peak_period": "Next day 18:00" if feeder_id == "F-12" else "Next day 19:00",
        "connected_consumer_count": 1850 if feeder_id == "F-12" else random.randint(500, 1200),
        "current_load_percent": 82 if feeder_id == "F-12" else random.randint(45, 80)
    })


# ==================================================
# 2. TRANSFORMERS
# F-12 has exactly four transformers: T-01 to T-04
# ==================================================

transformers = []

for i in range(1, 26):
    if i <= 4:
        feeder_id = "F-12"
    else:
        feeder_id = f"F-{((i - 5) % 11) + 1:02d}"

    transformers.append({
        "transformer_id": f"T-{i:02d}",
        "feeder_id": feeder_id,
        "location": f"Transformer Area {i}",
        "capacity_kva": 250,
        "current_load_percent": 95 if i == 4 else random.randint(40, 85),
        "asset_age_years": random.randint(2, 18),
        "recent_fault_count": 3 if i == 4 else random.randint(0, 2),
        "high_load_alert_count": 4 if i == 4 else random.randint(0, 1),
        "risk_level": "HIGH" if i == 4 else "LOW"
    })


# ==================================================
# 3. CONSUMERS
# ==================================================

consumers = []

villages = [
    "Market Village",
    "Green Village",
    "Lake Village",
    "Hill Village"
]

for i in range(1, 101):
    transformer_number = ((i - 1) // 25) + 1
    transformer_id = f"T-{transformer_number:02d}"

    village = (
        "Market Village" if transformer_number in [1, 4]
        else "Green Village"
    )

    consumers.append({
        "consumer_id": f"C-{i:03d}",
        "service_number": f"SVC-{10000+i}",
        "consumer_name": f"Sample Consumer {i}",
        "feeder_id": "F-12",
        "transformer_id": transformer_id,
        "village": village,
        "tariff_category": random.choice(["Domestic", "Commercial", "Agriculture"]),
        "critical_service": "Hospital" if i == 1 else "None"
    })

for i in range(101, 401):
    transformer = random.choice(transformers[4:])

    consumers.append({
        "consumer_id": f"C-{i:03d}",
        "service_number": f"SVC-{10000+i}",
        "consumer_name": f"Sample Consumer {i}",
        "feeder_id": transformer["feeder_id"],
        "transformer_id": transformer["transformer_id"],
        "village": random.choice(villages),
        "tariff_category": random.choice(["Domestic", "Commercial", "Agriculture"]),
        "critical_service": "None"
    })


# ==================================================
# 4. HISTORICAL LOAD
# ==================================================

load_history = []
start_date = (NOW - timedelta(days=180)).replace(minute=0, second=0, microsecond=0)

for day in range(180):
    for hour in range(24):
        timestamp = start_date + timedelta(days=day, hours=hour)

        for feeder in feeders:
            if feeder["feeder_id"] == "F-12":
                load_percent = random.randint(65, 82)
                if hour in [18, 19, 20]:
                    load_percent = random.randint(78, 86)
            else:
                load_percent = random.randint(35, 85)

            load_history.append({
                "timestamp": timestamp.strftime("%Y-%m-%d %H:%M"),
                "feeder_id": feeder["feeder_id"],
                "load_kw": round(500 * load_percent / 100, 2),
                "load_percent": load_percent
            })


# ==================================================
# 5. METER READINGS
# ==================================================

meter_readings = []

for day in range(30):
    reading_date = (NOW - timedelta(days=day)).strftime("%Y-%m-%d")

    for consumer in consumers:
        meter_readings.append({
            "reading_id": f"MR-{day+1:02d}-{consumer['consumer_id']}",
            "consumer_id": consumer["consumer_id"],
            "reading_date": reading_date,
            "consumption_kwh": round(random.uniform(2, 25), 2),
            "reading_status": "Recorded"
        })


# ==================================================
# 6. WEATHER
# ==================================================

weather = []

for day in range(180):
    date = (NOW - timedelta(days=day)).strftime("%Y-%m-%d")

    weather.append({
        "date": date,
        "region": "Andhra Pradesh",
        "temperature_c": random.randint(25, 44),
        "humidity_percent": random.randint(30, 90),
        "rainfall_mm": random.choice([0, 0, 0, 2, 5, 10, 20]),
        "weather_condition": random.choice(["Sunny", "Cloudy", "Rainy"])
    })


# ==================================================
# 7. COMPLAINTS
# ==================================================

complaints = []

complaint_samples = [
    ("Low voltage in our area", "English"),
    ("మా ప్రాంతంలో వోల్టేజ్ తక్కువగా ఉంది", "Telugu"),
    ("Maa area lo voltage takkuvaga undi", "Romanised Telugu"),
    ("Power supply interrupted", "English"),
    ("కరెంట్ రావడం లేదు", "Telugu"),
    ("Current ravatledu", "Romanised Telugu")
]

for i in range(1, 101):
    consumer = random.choice(consumers)
    description, language = random.choice(complaint_samples)

    complaints.append({
        "complaint_id": f"CMP-{i:03d}",
        "consumer_id": consumer["consumer_id"],
        "feeder_id": consumer["feeder_id"],
        "transformer_id": consumer["transformer_id"],
        "issue_type": random.choice(["Power Cut", "Low Voltage", "Meter Problem", "Damaged Equipment"]),
        "description": description,
        "language": language,
        "village": consumer["village"],
        "landmark": "Central Market" if consumer["village"] in ["Market Village", "Green Village"] else "Main Road",
        "reported_time": (NOW - timedelta(hours=random.randint(1, 720))).strftime("%Y-%m-%d %H:%M"),
        "status": "Pending"
    })

for i in range(101, 127):
    if i <= 113:
        village = "Market Village"
        transformer_id = "T-04"
    else:
        village = "Green Village"
        transformer_id = "T-02"

    description, language = complaint_samples[(i - 101) % len(complaint_samples)]

    consumers_for_transformer = [
        c for c in consumers if c["transformer_id"] == transformer_id
    ]
    consumer = consumers_for_transformer[(i - 101) % len(consumers_for_transformer)]

    complaints.append({
        "complaint_id": f"CMP-{i:03d}",
        "consumer_id": consumer["consumer_id"],
        "feeder_id": "F-12",
        "transformer_id": transformer_id,
        "issue_type": "Low Voltage",
        "description": description,
        "language": language,
        "village": village,
        "landmark": "Central Market",
        "reported_time": NOW.strftime("%Y-%m-%d %H:%M"),
        "status": "Pending"
    })


# ==================================================
# 8. OUTAGE HISTORY
# Correct feeder-transformer mapping and timestamps
# ==================================================

outage_history = []

for i in range(1, 21):

    # Select transformer first
    transformer = random.choice(transformers)

    # Use its actual feeder
    feeder_id = transformer["feeder_id"]

    # Ensure end time is after start time
    start = NOW - timedelta(days=random.randint(2, 90))
    end = start + timedelta(hours=random.randint(1, 8))

    outage_history.append({
        "outage_id": f"OUT-{i:03d}",
        "feeder_id": feeder_id,
        "transformer_id": transformer["transformer_id"],
        "start_time": start.strftime("%Y-%m-%d %H:%M"),
        "end_time": end.strftime("%Y-%m-%d %H:%M"),
        "outage_status": random.choice(["Confirmed", "Restored", "Under Investigation"]),
        "affected_consumers": random.randint(5, 200)
    })


# ==================================================
# 9. MAINTENANCE
# ==================================================

maintenance = []

for i in range(1, 31):
    transformer = random.choice(transformers)

    maintenance.append({
        "maintenance_id": f"MNT-{i:03d}",
        "asset_id": transformer["transformer_id"],
        "maintenance_date": (NOW + timedelta(days=random.randint(1, 30))).strftime("%Y-%m-%d"),
        "status": random.choice(["Scheduled", "Completed", "Pending"]),
        "notice_village": random.choice(villages)
    })

maintenance.append({
    "maintenance_id": "MNT-031",
    "asset_id": "T-04",
    "maintenance_date": NOW.strftime("%Y-%m-%d"),
    "status": "Scheduled",
    "notice_village": "Market Village"
})


# ==================================================
# 10. FIELD UPDATES
# ==================================================

field_updates = []

for i in range(1, 31):
    complaint = complaints[i - 1]

    field_updates.append({
        "update_id": f"UPD-{i:03d}",
        "complaint_id": complaint["complaint_id"],
        "asset_checked": random.choice(["T-01", "T-02", "T-03", "T-05"]),
        "crew_id": f"CREW-{random.randint(1, 5):02d}",
        "verification_status": random.choice(["Verified", "Pending", "Unverified"]),
        "field_notes": "Inspection update recorded",
        "update_time": (NOW - timedelta(hours=random.randint(1, 48))).strftime("%Y-%m-%d %H:%M")
    })

field_updates.append({
    "update_id": "UPD-031",
    "complaint_id": "CMP-101",
    "asset_checked": "T-08",
    "crew_id": "CREW-02",
    "verification_status": "Verified",
    "field_notes": "T-08 inspected; T-04 condition not confirmed",
    "update_time": NOW.strftime("%Y-%m-%d %H:%M")
})


# ==================================================
# 11. CREWS
# ==================================================

crews = []

for i in range(1, 6):
    crews.append({
        "crew_id": f"CREW-{i:02d}",
        "crew_name": f"Field Team {i}",
        "skills": random.choice(["Transformer Inspection", "Line Repair", "Meter Inspection"]),
        "availability": random.choice(["Available", "Busy", "On Leave"]),
        "location": random.choice(villages)
    })


# ==================================================
# 12. CALENDAR EVENTS
# ==================================================

calendar_events = [
    {
        "event_id": "EVT-001",
        "event_name": "Summer Peak Season",
        "event_date": NOW.strftime("%Y-%m-%d"),
        "event_type": "Seasonal",
        "area": "Andhra Pradesh",
        "demand_impact": "High"
    },
    {
        "event_id": "EVT-002",
        "event_name": "Agricultural Pumping Period",
        "event_date": (NOW + timedelta(days=2)).strftime("%Y-%m-%d"),
        "event_type": "Farming Activity",
        "area": "Rural Areas",
        "demand_impact": "High"
    },
    {
        "event_id": "EVT-003",
        "event_name": "Local Market Festival",
        "event_date": (NOW + timedelta(days=5)).strftime("%Y-%m-%d"),
        "event_type": "Local Event",
        "area": "Market Village",
        "demand_impact": "Medium"
    },
    {
        "event_id": "EVT-004",
        "event_name": "Public Holiday",
        "event_date": (NOW + timedelta(days=10)).strftime("%Y-%m-%d"),
        "event_type": "Holiday",
        "area": "Andhra Pradesh",
        "demand_impact": "Variable"
    }
]


# ==================================================
# SAVE ALL 12 DATASETS
# ==================================================

datasets = {
    "feeders.csv": feeders,
    "transformers.csv": transformers,
    "consumers.csv": consumers,
    "load_history.csv": load_history,
    "meter_readings.csv": meter_readings,
    "weather.csv": weather,
    "complaints.csv": complaints,
    "outage_history.csv": outage_history,
    "maintenance.csv": maintenance,
    "field_updates.csv": field_updates,
    "crews.csv": crews,
    "calendar_events.csv": calendar_events
}

print("\nGENERATING GRIDSMART DATASETS...\n")

for filename, records in datasets.items():
    save_csv(filename, records)

print("\nSUCCESS! All 12 GridSmart datasets generated.")
print("All records are fictional and created for demonstration.")
