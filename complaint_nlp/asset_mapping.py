
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

COMPLAINTS_FILE = PROJECT_ROOT / "data" / "complaints.csv"
CONSUMERS_FILE = PROJECT_ROOT / "data" / "consumers.csv"
TRANSFORMERS_FILE = PROJECT_ROOT / "data" / "transformers.csv"


# --------------------------------------------------
# 2. LOAD DATASETS
# --------------------------------------------------

def load_datasets():

    for file in [
        COMPLAINTS_FILE,
        CONSUMERS_FILE,
        TRANSFORMERS_FILE
    ]:
        if not file.exists():
            raise FileNotFoundError(f"Dataset not found: {file}")

    complaints = pd.read_csv(COMPLAINTS_FILE)
    consumers = pd.read_csv(CONSUMERS_FILE)
    transformers = pd.read_csv(TRANSFORMERS_FILE)

    return complaints, consumers, transformers


# --------------------------------------------------
# 3. NORMALIZE IDENTIFIERS
# --------------------------------------------------

def normalize_columns(df, columns):

    for column in columns:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.upper()
        )

    return df


# --------------------------------------------------
# 4. VERIFY TRANSFORMER-FEEDER RELATIONSHIP
# --------------------------------------------------

def verify_transformer_mapping(transformer_id, feeder_id, transformers):

    matching = transformers[
        transformers["transformer_id"] == transformer_id
    ]

    if matching.empty:
        return False, "Transformer ID not found in asset records."

    actual_feeders = set(matching["feeder_id"])

    if len(actual_feeders) != 1:
        return False, "Transformer has conflicting feeder mappings."

    actual_feeder = next(iter(actual_feeders))

    if actual_feeder != feeder_id:
        return False, (
            f"Feeder mismatch: transformer belongs to {actual_feeder}, "
            f"not {feeder_id}."
        )

    return True, "Transformer-feeder mapping verified."


# --------------------------------------------------
# 5. VERIFY CONSUMER AND COMPLAINT MAPPING
# --------------------------------------------------

def verify_complaint_mapping(
    complaint,
    consumers,
    transformers
):

    consumer_id = complaint["consumer_id"]
    reported_feeder = complaint["feeder_id"]
    reported_transformer = complaint["transformer_id"]

    result = {
        "complaint_id": complaint["complaint_id"],
        "consumer_id": consumer_id,
        "reported_feeder": reported_feeder,
        "reported_transformer": reported_transformer,
        "consumer_mapping": "NOT VERIFIED",
        "transformer_mapping": "NOT VERIFIED",
        "overall_status": "NEEDS VERIFICATION",
        "details": []
    }

    # Check consumer record.
    matching_consumers = consumers[
        consumers["consumer_id"] == consumer_id
    ]

    if matching_consumers.empty:
        result["details"].append(
            "Consumer ID not found in consumer records."
        )
        return result

    if len(matching_consumers) > 1:
        result["details"].append(
            "Duplicate consumer ID found."
        )
        return result

    consumer = matching_consumers.iloc[0]

    consumer_feeder = consumer["feeder_id"]
    consumer_transformer = consumer["transformer_id"]

    if (
        consumer_feeder == reported_feeder
        and consumer_transformer == reported_transformer
    ):
        result["consumer_mapping"] = "VERIFIED"
        result["details"].append(
            "Complaint feeder and transformer match consumer records."
        )
    else:
        result["details"].append(
            "Complaint asset details do not match consumer records."
        )

    # Verify transformer-feeder relationship.
    valid, message = verify_transformer_mapping(
        reported_transformer,
        reported_feeder,
        transformers
    )

    if valid:
        result["transformer_mapping"] = "VERIFIED"
        result["details"].append(message)
    else:
        result["details"].append(message)

    if (
        result["consumer_mapping"] == "VERIFIED"
        and result["transformer_mapping"] == "VERIFIED"
    ):
        result["overall_status"] = "VERIFIED"

    return result


# --------------------------------------------------
# 6. ANALYSE ALL COMPLAINTS
# --------------------------------------------------

def analyse_asset_mappings():

    complaints, consumers, transformers = load_datasets()

    # Normalize identifiers before comparison.
    complaints = normalize_columns(
        complaints,
        [
            "complaint_id",
            "consumer_id",
            "feeder_id",
            "transformer_id"
        ]
    )

    consumers = normalize_columns(
        consumers,
        [
            "consumer_id",
            "feeder_id",
            "transformer_id"
        ]
    )

    transformers = normalize_columns(
        transformers,
        [
            "transformer_id",
            "feeder_id"
        ]
    )

    results = []

    for _, complaint in complaints.iterrows():

        result = verify_complaint_mapping(
            complaint,
            consumers,
            transformers
        )

        results.append(result)

    return results


# --------------------------------------------------
# 7. DISPLAY RESULTS
# --------------------------------------------------

def display_results(results):

    print("\nGRIDSMART - ASSET MAPPING VERIFICATION")
    print("=" * 60)

    verified = sum(
        result["overall_status"] == "VERIFIED"
        for result in results
    )

    print("Total complaints:", len(results))
    print("Verified mappings:", verified)
    print("Needs verification:", len(results) - verified)

    for result in results:

        print("\nComplaint:", result["complaint_id"])
        print("Consumer:", result["consumer_id"])
        print("Reported feeder:", result["reported_feeder"])
        print("Reported transformer:", result["reported_transformer"])

        print("Consumer mapping:", result["consumer_mapping"])
        print("Transformer mapping:", result["transformer_mapping"])
        print("Overall status:", result["overall_status"])

        for detail in result["details"]:
            print("-", detail)


# --------------------------------------------------
# 8. MAIN PROGRAM
# --------------------------------------------------

def main():

    results = analyse_asset_mappings()

    display_results(results)


if __name__ == "__main__":
    main()

