
import pandas as pd
from pathlib import Path


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_ROOT / "data"

COMPLAINTS_FILE = DATA_FOLDER / "complaints.csv"
MAINTENANCE_FILE = DATA_FOLDER / "maintenance.csv"
FIELD_UPDATES_FILE = DATA_FOLDER / "field_updates.csv"


# --------------------------------------------------
# 2. LOAD DATASETS
# --------------------------------------------------

def load_datasets():

    files = [
        COMPLAINTS_FILE,
        MAINTENANCE_FILE,
        FIELD_UPDATES_FILE
    ]

    for file in files:
        if not file.exists():
            raise FileNotFoundError(
                f"Required dataset not found: {file}"
            )

    complaints = pd.read_csv(COMPLAINTS_FILE)
    maintenance = pd.read_csv(MAINTENANCE_FILE)
    field_updates = pd.read_csv(FIELD_UPDATES_FILE)

    return complaints, maintenance, field_updates


# --------------------------------------------------
# 3. NORMALIZE DATA
# --------------------------------------------------

def normalize_data(df, columns):

    for column in columns:

        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
        )

    return df


# --------------------------------------------------
# 4. FIND COMPLAINT
# --------------------------------------------------

def find_complaint(complaint_id, complaints):

    matching = complaints[
        complaints["complaint_id"].str.upper()
        == complaint_id.upper()
    ]

    if matching.empty:
        return None

    if len(matching) > 1:
        raise ValueError("Duplicate complaint ID found.")

    return matching.iloc[0]


# --------------------------------------------------
# 5. CHECK RELATED MAINTENANCE NOTICE
# --------------------------------------------------

def get_maintenance_information(complaint, maintenance):

    matching = maintenance[
        (maintenance["asset_id"].str.upper()
         == complaint["transformer_id"].upper())
        &
        (maintenance["notice_village"].str.lower()
         == complaint["village"].lower())
    ]

    if matching.empty:
        return {
            "found": False,
            "message": "No matching maintenance notice found.",
            "source": "maintenance.csv"
        }

    records = []

    for _, record in matching.iterrows():

        records.append({
            "maintenance_id": record["maintenance_id"],
            "date": record["maintenance_date"],
            "status": record["status"]
        })

    return {
        "found": True,
        "records": records,
        "source": "maintenance.csv"
    }


# --------------------------------------------------
# 6. CHECK FIELD VERIFICATION
# --------------------------------------------------

def get_field_information(complaint, field_updates):

    matching = field_updates[
        field_updates["complaint_id"].str.upper()
        == complaint["complaint_id"].upper()
    ]

    if matching.empty:
        return {
            "verified": False,
            "message": "No field update found for this complaint.",
            "last_verified": "Not available",
            "source": "No field record"
        }

    # A field update is accepted only if:
    # 1. Its verification status explicitly says Verified/Confirmed.
    # 2. The checked asset matches the complaint transformer.

    verified_records = matching[
        (
            matching["verification_status"].str.lower()
            .isin(["verified", "confirmed"])
        )
        &
        (
            matching["asset_checked"].str.upper()
            == complaint["transformer_id"].upper()
        )
    ]

    if verified_records.empty:

        latest = matching.sort_values(
            "update_time",
            ascending=False
        ).iloc[0]

        return {
            "verified": False,
            "message": (
                "Field information is not confirmed for the "
                "complaint's reported transformer."
            ),
            "last_verified": "Not available",
            "latest_update": latest["update_time"],
            "source": "field_updates.csv",
            "asset_checked": latest["asset_checked"],
            "verification_status": latest["verification_status"],
            "field_notes": latest["field_notes"]
        }

    latest = verified_records.sort_values(
        "update_time",
        ascending=False
    ).iloc[0]

    return {
        "verified": True,
        "message": "Matching transformer inspection verified.",
        "last_verified": latest["update_time"],
        "source": "field_updates.csv",
        "asset_checked": latest["asset_checked"],
        "field_notes": latest["field_notes"]
    }


# --------------------------------------------------
# 7. GENERATE ENGLISH UPDATE
# --------------------------------------------------

def generate_english_update(
    complaint,
    maintenance_info,
    field_info
):

    message = []

    message.append(
        f"Your electricity complaint "
        f"({complaint['complaint_id']}) has been received."
    )

    message.append(
        f"Reported issue: {complaint['issue_type']}."
    )

    message.append(
        f"Reported area: {complaint['village']}."
    )

    if maintenance_info["found"]:

        message.append("Related maintenance records:")

        for record in maintenance_info["records"]:

            message.append(
                f"{record['maintenance_id']}: "
                f"{record['status']} on {record['date']}."
            )

        message.append(
            "This notice applies to the reported village and asset."
        )

    else:

        message.append(
            "No matching maintenance notice was found "
            "in the available records."
        )

    if field_info["verified"]:

        message.append(
            "Field verification is recorded for the reported transformer."
        )

        message.append(
            f"Last verified: {field_info['last_verified']}."
        )

        message.append(
            f"Field notes: {field_info['field_notes']}."
        )

    else:

        message.append(
            "The reported issue has not yet been confirmed "
            "by a matching field inspection."
        )

        message.append(
            "The available field information requires verification."
        )

    message.append(
        "This update does not confirm a power outage or restoration."
    )

    message.append(
        "Please wait for an authorised update from the electricity team."
    )

    return "\n".join(message)


# --------------------------------------------------
# 8. GENERATE TELUGU UPDATE
# --------------------------------------------------

def generate_telugu_update(
    complaint,
    maintenance_info,
    field_info
):

    message = []

    message.append(
        f"మీ విద్యుత్ ఫిర్యాదు "
        f"({complaint['complaint_id']}) స్వీకరించబడింది."
    )

    message.append(
        f"ఫిర్యాదు రకం: {complaint['issue_type']}."
    )

    message.append(
        f"నివేదించిన ప్రాంతం: {complaint['village']}."
    )

    if maintenance_info["found"]:

        message.append(
            "సంబంధిత నిర్వహణ రికార్డులు:"
        )

        for record in maintenance_info["records"]:

            message.append(
                f"{record['maintenance_id']}: "
                f"{record['date']} తేదీన స్థితి "
                f"{record['status']}."
            )

    else:

        message.append(
            "అందుబాటులో ఉన్న రికార్డుల్లో "
            "సంబంధిత నిర్వహణ నోటీసు కనుగొనబడలేదు."
        )

    if field_info["verified"]:

        message.append(
            "నివేదించిన ట్రాన్స్‌ఫార్మర్ తనిఖీ "
            "ధృవీకరించబడినట్లు రికార్డులో ఉంది."
        )

        message.append(
            f"చివరిగా ధృవీకరించిన సమయం: "
            f"{field_info['last_verified']}."
        )

    else:

        message.append(
            "నివేదించిన సమస్యకు సంబంధించిన "
            "క్షేత్రస్థాయి తనిఖీ ఇంకా ధృవీకరించబడలేదు."
        )

        message.append(
            "మరింత ధృవీకరణ అవసరం."
        )

    message.append(
        "ఈ సమాచారం విద్యుత్ సరఫరా నిలిచిపోయిందని "
        "లేదా పునరుద్ధరించబడిందని నిర్ధారించదు."
    )

    message.append(
        "విద్యుత్ శాఖ అధికారిక సమాచారం కోసం వేచి ఉండండి."
    )

    return "\n".join(message)


# --------------------------------------------------
# 9. GENERATE COMPLETE UPDATE
# --------------------------------------------------

def generate_consumer_update(complaint_id):

    complaints, maintenance, field_updates = load_datasets()

    complaints = normalize_data(
        complaints,
        [
            "complaint_id",
            "issue_type",
            "feeder_id",
            "transformer_id",
            "village"
        ]
    )

    maintenance = normalize_data(
        maintenance,
        [
            "maintenance_id",
            "asset_id",
            "maintenance_date",
            "status",
            "notice_village"
        ]
    )

    field_updates = normalize_data(
        field_updates,
        [
            "complaint_id",
            "asset_checked",
            "verification_status",
            "field_notes",
            "update_time"
        ]
    )

    complaint = find_complaint(
        complaint_id,
        complaints
    )

    if complaint is None:
        print("Complaint ID not found.")
        return

    maintenance_info = get_maintenance_information(
        complaint,
        maintenance
    )

    field_info = get_field_information(
        complaint,
        field_updates
    )

    english = generate_english_update(
        complaint,
        maintenance_info,
        field_info
    )

    telugu = generate_telugu_update(
        complaint,
        maintenance_info,
        field_info
    )

    print("\nGRIDSMART - CONSUMER UPDATE GENERATOR")
    print("=" * 60)

    print("Complaint ID:", complaint["complaint_id"])
    print("Village:", complaint["village"])
    print("Feeder:", complaint["feeder_id"])
    print("Transformer:", complaint["transformer_id"])

    print("\nFIELD VERIFICATION")
    print("-" * 45)
    print("Verified:", field_info["verified"])
    print("Information:", field_info["message"])
    print("Last verified:", field_info["last_verified"])

    if "latest_update" in field_info:
        print("Latest field update:", field_info["latest_update"])

    print("Field source:", field_info["source"])

    print("\nMAINTENANCE INFORMATION")
    print("-" * 45)

    if maintenance_info["found"]:

        for record in maintenance_info["records"]:
            print(record)

    else:
        print(maintenance_info["message"])

    print("\nENGLISH MESSAGE DRAFT")
    print("-" * 45)
    print(english)

    print("\nTELUGU MESSAGE DRAFT")
    print("-" * 45)
    print(telugu)

    print("\nSOURCE INFORMATION")
    print("-" * 45)
    print("Complaint source: complaints.csv")
    print("Maintenance source:", maintenance_info["source"])
    print("Field source:", field_info["source"])

    print("\nIMPORTANT")
    print("These are draft messages only.")
    print("Human approval is required before sending.")


# --------------------------------------------------
# 10. MAIN PROGRAM
# --------------------------------------------------

def main():

    complaint_id = input(
        "\nEnter complaint ID (example CMP-112): "
    ).strip()

    if not complaint_id:
        complaint_id = "CMP-112"

    generate_consumer_update(complaint_id)


if __name__ == "__main__":
    main()
