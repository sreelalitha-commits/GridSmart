
import pandas as pd
from pathlib import Path
from sentence_transformers import SentenceTransformer
import faiss

from complaint_classifier import classify_complaint


# --------------------------------------------------
# 1. PROJECT PATHS AND MODEL
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
COMPLAINTS_FILE = PROJECT_ROOT / "data" / "complaints.csv"

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


# --------------------------------------------------
# 2. LOAD MODEL
# --------------------------------------------------

def load_model():

    print("\nLoading multilingual AI model...")

    model = SentenceTransformer(MODEL_NAME)

    print("Model loaded successfully!")

    return model


# --------------------------------------------------
# 3. LOAD COMPLAINTS
# --------------------------------------------------

def load_complaints():

    if not COMPLAINTS_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {COMPLAINTS_FILE}"
        )

    df = pd.read_csv(COMPLAINTS_FILE)

    required_columns = [
        "complaint_id",
        "description",
        "language",
        "village",
        "transformer_id"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    df["description"] = df["description"].fillna("").astype(str)

    # Classify every stored complaint
    df["predicted_category"] = df["description"].apply(
        classify_complaint
    )

    return df


# --------------------------------------------------
# 4. CREATE FAISS INDEX
# --------------------------------------------------

def create_search_index(df, model):

    descriptions = df["description"].tolist()

    embeddings = model.encode(
        descriptions,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    embeddings = embeddings.astype("float32")

    index = faiss.IndexFlatIP(embeddings.shape[1])

    index.add(embeddings)

    print("\nFAISS index created successfully!")
    print("Total indexed complaints:", index.ntotal)

    return index


# --------------------------------------------------
# 5. CATEGORY-AWARE SEMANTIC SEARCH
# --------------------------------------------------

def search_complaints(query, df, model, index, top_k=5):

    # Identify the category of the search query
    query_category = classify_complaint(query)

    print("\nDetected query category:", query_category)

    # Convert query into an embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    # Retrieve similarity scores for all complaints
    scores, indices = index.search(
        query_embedding,
        len(df)
    )

    candidates = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        complaint = df.iloc[idx]

        complaint_category = complaint["predicted_category"]

        category_match = (
            query_category != "Other"
            and query_category == complaint_category
        )

        candidates.append({
            "complaint_id": complaint["complaint_id"],
            "description": complaint["description"],
            "language": complaint["language"],
            "category": complaint_category,
            "village": complaint["village"],
            "transformer_id": complaint["transformer_id"],
            "similarity_score": round(float(score), 3),
            "category_match": category_match
        })

    # Prioritize matching categories, then semantic similarity
    candidates.sort(
        key=lambda item: (
            item["category_match"],
            item["similarity_score"]
        ),
        reverse=True
    )

    return candidates[:top_k]


# --------------------------------------------------
# 6. DISPLAY SEARCH RESULTS
# --------------------------------------------------

def display_results(query, results):

    print("\n" + "=" * 65)
    print("SEARCH QUERY:", query)
    print("=" * 65)

    if not results:
        print("No matching complaints found.")
        return

    for position, result in enumerate(results, start=1):

        print(f"\nResult {position}")

        print("Complaint ID:", result["complaint_id"])
        print("Description:", result["description"])
        print("Language:", result["language"])
        print("Category:", result["category"])
        print("Village:", result["village"])
        print("Transformer:", result["transformer_id"])
        print("Similarity:", result["similarity_score"])
        print("Category Match:", result["category_match"])


# --------------------------------------------------
# 7. MAIN PROGRAM
# --------------------------------------------------

def main():

    df = load_complaints()

    model = load_model()

    index = create_search_index(df, model)

    test_queries = [
        "Current is not coming in my area",
        "కరెంట్ రావడం లేదు",
        "Current ravatledu"
    ]

    for query in test_queries:

        results = search_complaints(
            query,
            df,
            model,
            index,
            top_k=5
        )

        display_results(query, results)


if __name__ == "__main__":
    main()
