
import pandas as pd
import re
from pathlib import Path


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
COMPLAINTS_FILE = PROJECT_ROOT / "data" / "complaints.csv"


# --------------------------------------------------
# 2. LOAD COMPLAINT DATA
# --------------------------------------------------

def load_complaints():
    """Load complaints from the shared GridSmart dataset."""

    if not COMPLAINTS_FILE.exists():
        raise FileNotFoundError(
            f"Complaints dataset not found: {COMPLAINTS_FILE}"
        )

    return pd.read_csv(COMPLAINTS_FILE)


# --------------------------------------------------
# 3. NORMALIZE TEXT
# --------------------------------------------------

def normalize_text(text):
    """Convert text into a consistent format."""

    if pd.isna(text):
        return ""

    text = str(text).lower().strip()
    text = re.sub(r"\s+", " ", text)

    return text


# --------------------------------------------------
# 4. CLASSIFY COMPLAINTS
# --------------------------------------------------

def classify_complaint(description):
    """Classify English, Telugu and Romanised Telugu complaints."""

    text = normalize_text(description)

    categories = {

        "Power Cut": [
            "power cut",
            "no power",
            "no electricity",
            "power supply interrupted",
            "current is not coming",
            "current not coming",
            "electricity is not coming",
            "no power supply",
            "power is not available",
            "there is no electricity",
            "current ravatledu",
            "current raavatledu",
            "current ledu",
            "karent ledu",
            "కరెంట్ రావడం లేదు",
            "కరెంటు లేదు",
            "విద్యుత్ లేదు"
        ],

        "Low Voltage": [
            "low voltage",
            "voltage low",
            "voltage takkuva",
            "current weak",
            "weak current",
            "low power voltage",
            "maa area lo voltage takkuvaga undi",
            "voltage sarigga ledu",
            "తక్కువ వోల్టేజ్",
            "మా ప్రాంతంలో వోల్టేజ్ తక్కువగా ఉంది",
            "వోల్టేజ్ సరిగా లేదు"
        ],

        "Meter Issue": [
            "meter problem",
            "meter not working",
            "meter pani cheyatledu",
            "meter stopped",
            "meter damaged",
            "మీటర్ పనిచేయడం లేదు",
            "మీటర్ సమస్య"
        ],

        "Transformer Issue": [
            "transformer problem",
            "transformer damaged",
            "transformer issue",
            "transformer failure",
            "transformer not working",
            "ట్రాన్స్ఫార్మర్ సమస్య",
            "ట్రాన్స్ఫార్మర్ పనిచేయడం లేదు"
        ]
    }

    for category, keywords in categories.items():

        for keyword in keywords:

            if keyword in text:
                return category

    return "Other"


# --------------------------------------------------
# 5. ANALYSE ALL COMPLAINTS
# --------------------------------------------------

def analyse_complaints():

    df = load_complaints()

    df["predicted_category"] = df["description"].apply(
        classify_complaint
    )

    print("\nGRIDSMART - COMPLAINT ANALYSIS")
    print("=" * 45)

    print("\nTotal complaints:", len(df))

    print("\nComplaint categories:")

    print(df["predicted_category"].value_counts())

    print("\nSample analysed complaints:")

    print(
        df[
            [
                "complaint_id",
                "description",
                "language",
                "predicted_category"
            ]
        ].head(10).to_string(index=False)
    )

    return df


# --------------------------------------------------
# 6. TEST DIFFERENT LANGUAGE QUERIES
# --------------------------------------------------

def test_classification():

    test_cases = [
        ("Current is not coming in my area", "Power Cut"),
        ("No electricity in our village", "Power Cut"),
        ("కరెంట్ రావడం లేదు", "Power Cut"),
        ("Current ravatledu", "Power Cut"),
        ("Low voltage in our area", "Low Voltage"),
        ("మా ప్రాంతంలో వోల్టేజ్ తక్కువగా ఉంది", "Low Voltage"),
        ("Maa area lo voltage takkuvaga undi", "Low Voltage"),
        ("Meter not working", "Meter Issue"),
        ("Transformer damaged", "Transformer Issue")
    ]

    print("\nCLASSIFICATION TESTS")
    print("=" * 45)

    passed = 0

    for description, expected in test_cases:

        predicted = classify_complaint(description)

        status = "PASS" if predicted == expected else "FAIL"

        if predicted == expected:
            passed += 1

        print(f"\nInput: {description}")
        print(f"Expected: {expected}")
        print(f"Predicted: {predicted}")
        print(f"Result: {status}")

    print("\nTEST SUMMARY")
    print(f"Passed: {passed}/{len(test_cases)}")


# --------------------------------------------------
# 7. MAIN PROGRAM
# --------------------------------------------------

if __name__ == "__main__":

    analysed_data = analyse_complaints()

    test_classification()


