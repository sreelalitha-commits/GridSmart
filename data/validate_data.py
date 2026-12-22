import csv
import os

folder = os.path.dirname(__file__)

def read_csv(name):
    with open(os.path.join(folder, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

feeders = read_csv("feeders.csv")
transformers = read_csv("transformers.csv")
consumers = read_csv("consumers.csv")
complaints = read_csv("complaints.csv")
outages = read_csv("outage_history.csv")

print("\n--- GRIDSMART VALIDATION ---")

# F-12 checks
f12 = next(f for f in feeders if f["feeder_id"] == "F-12")
f12_transformers = [
    t for t in transformers if t["feeder_id"] == "F-12"
]

print("\nF-12 SCENARIO")
print("Connected consumers:", f12["connected_consumer_count"])
print("Usual peak load:", f12["usual_peak_load_percent"])
print("Predicted peak load:", f12["predicted_peak_load_percent"])
print("Transformers connected:", len(f12_transformers))

# T-04 checks
t04 = next(t for t in transformers if t["transformer_id"] == "T-04")
print("\nT-04 SCENARIO")
print("High-load alerts:", t04["high_load_alert_count"])
print("Risk level:", t04["risk_level"])

# Relationship checks
transformer_map = {
    t["transformer_id"]: t["feeder_id"]
    for t in transformers
}

errors = []

for c in consumers:
    if transformer_map.get(c["transformer_id"]) != c["feeder_id"]:
        errors.append(f"Consumer mapping error: {c['consumer_id']}")

for c in complaints:
    if transformer_map.get(c["transformer_id"]) != c["feeder_id"]:
        errors.append(f"Complaint mapping error: {c['complaint_id']}")

for o in outages:
    if transformer_map.get(o["transformer_id"]) != o["feeder_id"]:
        errors.append(f"Outage mapping error: {o['outage_id']}")

print("\nDATA RELATIONSHIP CHECK")
if errors:
    for error in errors:
        print("ERROR:", error)
else:
    print("All feeder-transformer relationships are consistent.")

print("\nTotal relationship errors:", len(errors))