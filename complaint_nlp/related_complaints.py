
import pandas as pd
from pathlib import Path
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from complaint_classifier import classify_complaint


# --------------------------------------------------
# 1. PROJECT PATHS AND MODEL
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

COMPLAINTS_FILE = PROJECT_ROOT / "data" / "complaints.csv"

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

def load_complaints():

    if not COMPLAINTS_FILE.exists():
        raise FileNotFoundError("Complaints dataset not found.")

    df = pd.read_csv(COMPLAINTS_FILE)

    required_columns = [
        "complaint_id",
        "description",
        "language",
        "village",
        "landmark",
        "feeder_id",
        "transformer_id"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    for column in ["description", "village", "landmark",
                   "feeder_id", "transformer_id"]:

        df[column] = df[column].fillna("").astype(str).str.strip()

    df["predicted_category"] = df["description"].apply(
        classify_complaint
    )

    return df


# --------------------------------------------------
# 3. LOAD MULTILINGUAL MODEL
# --------------------------------------------------

def load_model():

    print("\nLoading multilingual model...")

    model = SentenceTransformer(MODEL_NAME)

    print("Model loaded successfully!")

    return model


# --------------------------------------------------
# 4. DETECT RELATED COMPLAINTS
# --------------------------------------------------

def find_related_complaints(
    complaint_id,
    df,
    model,
    similarity_threshold=0.65
):

    selected = df[
        df["complaint_id"] == complaint_id
    ]

    if selected.empty:
        print("Complaint ID not found.")
        return []

    target = selected.iloc[0]

    target_embedding = model.encode(
        [target["description"]],
        normalize_embeddings=True
    )

    all_embeddings = model.encode(
        df["description"].tolist(),
        normalize_embeddings=True
    )

    similarities = cosine_similarity(
        target_embedding,
        all_embeddings
    )[0]

    related = []

    for index, candidate in df.iterrows():

        if candidate["complaint_id"] == complaint_id:
            continue

        similarity = float(similarities[index])

        category_match = (
            target["predicted_category"]
            == candidate["predicted_category"]
            and target["predicted_category"] != "Other"
        )

        same_village = (
            target["village"].lower()
            == candidate["village"].lower()
            and target["village"] != ""
        )

        same_landmark = (
            target["landmark"].lower()
            == candidate["landmark"].lower()
            and target["landmark"] != ""
        )

        same_transformer = (
            target["transformer_id"]
            == candidate["transformer_id"]
            and target["transformer_id"] != ""
        )

        same_feeder = (
            target["feeder_id"]
            == candidate["feeder_id"]
            and target["feeder_id"] != ""
        )

        # Do not merge complaints with conflicting
        # known transformer or village information.
        transformer_conflict = (
            target["transformer_id"] != ""
            and candidate["transformer_id"] != ""
            and not same_transformer
        )

        village_conflict = (
            target["village"] != ""
            and candidate["village"] != ""
            and not same_village
        )

        # Shared landmark alone is insufficient.
        if (
            category_match
            and similarity >= similarity_threshold
            and not transformer_conflict
            and not village_conflict
            and (
                same_transformer
                or same_village
            )
        ):

            reasons = []

            if same_transformer:
                reasons.append("Same transformer")

            if same_feeder:
                reasons.append("Same feeder")

            if same_village:
                reasons.append("Same village")

            if same_landmark:
                reasons.append("Same landmark")

            reasons.append("Matching complaint category")
            reasons.append("Similar complaint description")

            related.append({
                "complaint_id": candidate["complaint_id"],
                "description": candidate["description"],
                "village": candidate["village"],
                "landmark": candidate["landmark"],
                "feeder_id": candidate["feeder_id"],
                "transformer_id": candidate["transformer_id"],
                "similarity": round(similarity, 3),
                "reasons": reasons
            })

    related.sort(
        key=lambda item: (
            item["similarity"],
            item["transformer_id"] == target["transformer_id"]
        ),
        reverse=True
    )

    return related


# --------------------------------------------------
# 5. DISPLAY RELATED COMPLAINTS
# --------------------------------------------------

def display_related(complaint_id, results):

    print("\nRELATED COMPLAINT ANALYSIS")
    print("=" * 50)

    print("Reference complaint:", complaint_id)

    if not results:
        print("No sufficiently supported related complaints found.")
        return

    print("Potential related complaints:", len(results))

    for result in results:

        print("\nComplaint ID:", result["complaint_id"])
        print("Description:", result["description"])
        print("Village:", result["village"])
        print("Landmark:", result["landmark"])
        print("Feeder:", result["feeder_id"])
        print("Transformer:", result["transformer_id"])
        print("Similarity:", result["similarity"])

        print("Reasons:")

        for reason in result["reasons"]:
            print("-", reason)


# --------------------------------------------------
# 6. MAIN PROGRAM
# --------------------------------------------------

def main():

    df = load_complaints()

    model = load_model()

    complaint_id = "CMP-112"

    results = find_related_complaints(
        complaint_id,
        df,
        model
    )

    display_related(complaint_id, results)


if __name__ == "__main__":
    main()
