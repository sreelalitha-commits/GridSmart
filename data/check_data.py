import csv
import os

folder = os.path.dirname(__file__)

for filename in sorted(os.listdir(folder)):
    if filename.endswith(".csv"):
        path = os.path.join(folder, filename)

        with open(path, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            rows = list(reader)

        print(f"\n{filename}")
        print("Records:", len(rows))
        print("Columns:", reader.fieldnames)