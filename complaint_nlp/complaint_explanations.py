
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from complaint_classifier import classify_complaint

# Load complaint dataset
DATA_PATH = "data/complaints.csv"

df = pd.read_csv(DATA_PATH)
df = df.fillna("")

# Load multilingual model
print("Loading multilingual model...")
model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)
print("Model loaded successfully!")


def explain_relationship(id1, id2):
    complaint1 = df[df["complaint_id"] == id1]
    complaint2 = df[df["complaint_id"] == id2]

    if complaint1.empty or complaint2.empty:
        print("Error: One or both complaint IDs were not found.")
        return

    c1 = complaint1.iloc[0]
    c2 = complaint2.iloc[0]

    text1 = str(c1["description"])
    text2 = str(c2["description"])

    # Calculate semantic similarity
    embeddings = model.encode([text1, text2])
    similarity = cosine_similarity(
        [embeddings[0]], [embeddings[1]]
    )[0][0]

    # Predict complaint categories
    category1 = classify_complaint(text1)
    category2 = classify_complaint(text2)

    same_village = str(c1["village"]).strip().lower() == str(c2["village"]).strip().lower()
    same_feeder = str(c1["feeder_id"]).strip().lower() == str(c2["feeder_id"]).strip().lower()
    same_transformer = str(c1["transformer_id"]).strip().lower() == str(c2["transformer_id"]).strip().lower()

    landmark1 = str(c1["landmark"]).strip().lower()
    landmark2 = str(c2["landmark"]).strip().lower()
    same_landmark = bool(landmark1 and landmark2 and landmark1 == landmark2)

    category_match = category1 == category2

    # Identify conflicting location or asset information
    village_conflict = bool(
        c1["village"] and c2["village"] and not same_village
    )
    transformer_conflict = bool(
        c1["transformer_id"]
        and c2["transformer_id"]
        and not same_transformer
    )

    print("\nGRIDSMART - COMPLAINT RELATIONSHIP EXPLANATION")
    print("=" * 55)

    print(f"Complaint 1: {id1}")
    print(f"Description: {text1}")
    print(f"Predicted category: {category1}")

    print(f"\nComplaint 2: {id2}")
    print(f"Description: {text2}")
    print(f"Predicted category: {category2}")

    print("\nRELATIONSHIP ANALYSIS")
    print("-" * 55)

    print(f"Semantic similarity: {similarity:.2f}")
    print(f"Category match: {category_match}")
    print(f"Same village: {same_village}")
    print(f"Same feeder: {same_feeder}")
    print(f"Same transformer: {same_transformer}")
    print(f"Same landmark: {same_landmark}")

    print("\nWHY ARE THEY RELATED?")
    reasons = []

    if similarity >= 0.65:
        reasons.append("Their complaint descriptions are semantically similar.")

    if category_match:
        reasons.append("Both complaints belong to the same predicted category.")

    if same_village:
        reasons.append("Both complaints were reported from the same village.")

    if same_feeder:
        reasons.append("Both complaints are mapped to the same feeder.")

    if same_transformer:
        reasons.append("Both complaints are mapped to the same transformer.")

    if same_landmark:
        reasons.append("Both complaints mention the same landmark (supporting context only).")

    if reasons:
        for reason in reasons:
            print("- " + reason)
    else:
        print("No strong supporting relationship was found.")

    print("\nFINAL ASSESSMENT")
    print("-" * 55)

    related = (
        similarity >= 0.65
        and category_match
        and (same_village or same_transformer)
        and not village_conflict
        and not transformer_conflict
    )

    if related:
        print("Result: POTENTIALLY RELATED COMPLAINTS")
    else:
        print("Result: NOT ESTABLISHED AS RELATED")

    if village_conflict:
        print("Warning: The complaints belong to different villages.")

    if transformer_conflict:
        print("Warning: The complaints are mapped to different transformers.")

    if same_landmark and not same_village:
        print("Note: A shared landmark alone is not enough to establish a relationship.")

    print("\nNote: Similarity is a model score, not a probability.")
    print("This analysis does not confirm a common outage or electrical fault.")


if __name__ == "__main__":
    print("\nGRIDSMART - COMPLAINT EXPLANATION MODULE")

    first_id = input("Enter first complaint ID (default CMP-112): ").strip()
    second_id = input("Enter second complaint ID (default CMP-064): ").strip()

    first_id = first_id or "CMP-112"
    second_id = second_id or "CMP-064"

    explain_relationship(first_id, second_id)
