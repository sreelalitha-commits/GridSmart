
import pandas as pd
from pathlib import Path

from complaint_classifier import classify_complaint


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
COMPLAINTS_FILE = PROJECT_ROOT / "data" / "complaints.csv"


# --------------------------------------------------
# 2. LOAD COMPLAINTS
# --------------------------------------------------

def load_complaints():

    if not COMPLAINTS_FILE.exists():
        raise FileNotFoundError(
            f"Complaints dataset not found: {COMPLAINTS_FILE}"
        )

    df = pd.read_csv(COMPLAINTS_FILE)

    required_columns = [
        "complaint_id",
        "description",
        "feeder_id",
        "transformer_id",
        "village",
        "landmark"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    for column in required_columns:
        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
        )

    if "language" in df.columns:
        df["language"] = (
            df["language"]
            .fillna("")
            .astype(str)
            .str.strip()
        )

    df["predicted_category"] = df["description"].apply(
        classify_complaint
    )

    return df


# --------------------------------------------------
# 3. GROUP COMPLAINTS BY LOCATION AND ASSET
# --------------------------------------------------

def group_complaints(df):

    # Exclude records with incomplete asset/location mappings.
    valid = df[
        (df["village"] != "") &
        (df["feeder_id"] != "") &
        (df["transformer_id"] != "") &
        (df["predicted_category"] != "Other")
    ].copy()

    # Shared landmarks alone must never merge different villages.
    group_columns = [
        "village",
        "feeder_id",
        "transformer_id",
        "predicted_category"
    ]

    grouped = valid.groupby(
        group_columns,
        dropna=False
    )

    clusters = []

    for keys, group in grouped:

        village, feeder, transformer, category = keys

        clusters.append({
            "village": village,
            "feeder_id": feeder,
            "transformer_id": transformer,
            "category": category,
            "complaint_count": len(group),
            "complaint_ids": group["complaint_id"].tolist(),

            "landmarks": sorted(
                set(
                    landmark for landmark in group["landmark"]
                    if landmark
                )
            ),

            "languages": sorted(
                set(
                    language for language in group["language"]
                    if language
                )
            ) if "language" in group.columns else [],

            "cluster_status": "Potential complaint cluster",

            "evidence": [
                "Same village",
                "Same feeder",
                "Same transformer",
                "Same predicted complaint category"
            ]
        })

    return clusters


# --------------------------------------------------
# 4. FLAG INCOMPLETE MAPPINGS
# --------------------------------------------------

def find_unmapped_complaints(df):

    missing = df[
        (df["village"] == "") |
        (df["feeder_id"] == "") |
        (df["transformer_id"] == "")
    ]

    return missing[
        [
            "complaint_id",
            "village",
            "feeder_id",
            "transformer_id"
        ]
    ]


# --------------------------------------------------
# 5. DISPLAY CLUSTERS
# --------------------------------------------------

def display_clusters(clusters):

    print("\nGRIDSMART - LOCATION-BASED COMPLAINT GROUPING")
    print("=" * 60)

    print("Potential clusters found:", len(clusters))

    for number, cluster in enumerate(clusters, start=1):

        print(f"\nCLUSTER {number}")
        print("-" * 45)

        print("Village:", cluster["village"])
        print("Feeder:", cluster["feeder_id"])
        print("Transformer:", cluster["transformer_id"])
        print("Category:", cluster["category"])
        print("Complaint count:", cluster["complaint_count"])

        print(
            "Complaint IDs:",
            ", ".join(cluster["complaint_ids"])
        )

        print("Landmarks:", ", ".join(cluster["landmarks"]))
        print("Languages:", ", ".join(cluster["languages"]))
        print("Status:", cluster["cluster_status"])

        print("Evidence:")

        for reason in cluster["evidence"]:
            print("-", reason)


# --------------------------------------------------
# 6. TEST THE SHARED-LANDMARK SCENARIO
# --------------------------------------------------

def test_shared_landmark_scenario(df, clusters):

    print("\nSHARED-LANDMARK SAFETY TEST")
    print("=" * 60)

    scenario = df[
        df["complaint_id"].isin(
            [f"CMP-{number}" for number in range(101, 127)]
        )
    ]

    market = scenario[
        scenario["village"] == "Market Village"
    ]

    green = scenario[
        scenario["village"] == "Green Village"
    ]

    print("Market Village complaints:", len(market))
    print("Green Village complaints:", len(green))

    market_transformers = set(market["transformer_id"])
    green_transformers = set(green["transformer_id"])

    print("Market Village transformers:", market_transformers)
    print("Green Village transformers:", green_transformers)

    # Map every complaint ID to its generated cluster.
    complaint_to_cluster = {}

    for cluster in clusters:
        for complaint_id in cluster["complaint_ids"]:
            complaint_to_cluster[complaint_id] = cluster

    # Verify that every scenario complaint remains in its
    # correct village and transformer cluster.
    correct_mapping = True

    for _, complaint in scenario.iterrows():

        complaint_id = complaint["complaint_id"]
        village = complaint["village"]
        transformer = complaint["transformer_id"]

        cluster = complaint_to_cluster.get(complaint_id)

        if cluster is None:
            correct_mapping = False
            continue

        if (
            cluster["village"] != village
            or cluster["transformer_id"] != transformer
        ):
            correct_mapping = False

    # Identify clusters containing the critical scenario records.
    scenario_ids = set(scenario["complaint_id"])

    scenario_clusters = [
        cluster for cluster in clusters
        if scenario_ids.intersection(cluster["complaint_ids"])
    ]

    # Expected: two villages × two complaint categories = four clusters.
    print("\nCategory-based clusters:", len(scenario_clusters))

    passed = (
        len(scenario) == 26
        and len(market) == 13
        and len(green) == 13
        and market_transformers == {"T-04"}
        and green_transformers == {"T-02"}
        and len(scenario_clusters) == 4
        and correct_mapping
    )

    print(
        "\nExpected: 26 complaints correctly separated "
        "by village, transformer and category."
    )

    print("Result:", "PASS" if passed else "CHECK REQUIRED")

    if passed:
        print(
            "Shared landmark did not cause incorrect complaint merging."
        )
        print(
            "All scenario complaints retain their correct asset mappings."
        )
    else:
        print(
            "Review complaint records, categories and asset mappings."
        )


# --------------------------------------------------
# 7. MAIN PROGRAM
# --------------------------------------------------

def main():

    df = load_complaints()

    clusters = group_complaints(df)

    display_clusters(clusters)

    unmapped = find_unmapped_complaints(df)

    print("\nMAPPING VERIFICATION")
    print("=" * 60)

    print(
        "Complaints needing mapping verification:",
        len(unmapped)
    )

    if not unmapped.empty:
        print(unmapped.to_string(index=False))

    test_shared_landmark_scenario(df, clusters)


# --------------------------------------------------
# 8. RUN PROGRAM
# --------------------------------------------------

if __name__ == "__main__":
    main()
