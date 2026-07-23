"""
Movie Recommendation System (No scikit-learn required)
========================================================
Same two approaches as before, but TF-IDF and cosine similarity
are implemented from scratch using only numpy + pandas.

1. Content-Based Filtering  -> manual TF-IDF + cosine similarity
2. Collaborative Filtering  -> item-item similarity on ratings matrix
3. Hybrid                   -> weighted blend of both

Install requirements:
    pip install pandas numpy --break-system-packages

Author: Deepak
"""

from __future__ import annotations
import re
import math
from collections import Counter
import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# 1. SAMPLE DATA  (replace with pd.read_csv("movies.csv") / ("ratings.csv"))
# ---------------------------------------------------------------------------

MOVIES = pd.DataFrame({
    "movie_id": range(1, 11),
    "title": [
        "The Matrix", "Inception", "Interstellar", "The Notebook",
        "Titanic", "John Wick", "Mad Max: Fury Road", "La La Land",
        "The Dark Knight", "Avengers: Endgame",
    ],
    "genres": [
        "Action Sci-Fi", "Action Sci-Fi Thriller", "Sci-Fi Drama Adventure",
        "Romance Drama", "Romance Drama", "Action Thriller",
        "Action Adventure Sci-Fi", "Romance Musical Drama",
        "Action Crime Thriller", "Action Adventure Sci-Fi",
    ],
    "description": [
        "A hacker discovers reality is a simulation and fights machines",
        "A thief steals secrets by entering people's dreams",
        "Explorers travel through a wormhole to save humanity",
        "A poor man falls in love with a rich woman in the 1940s",
        "A love story aboard a doomed ocean liner",
        "A retired hitman seeks vengeance for his stolen car and dog",
        "A woman leads a rebellion in a post-apocalyptic wasteland",
        "A jazz musician and an actress fall in love in Los Angeles",
        "A vigilante fights crime and chaos in Gotham City",
        "Superheroes assemble to undo a universe-ending snap",
    ],
})

RATINGS = pd.DataFrame({
    "user_id":  [1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5],
    "movie_id": [1, 2, 9, 4, 5, 8, 1, 7, 10, 2, 3, 9, 4, 8, 5],
    "rating":   [5, 4, 5, 5, 4, 5, 4, 5, 4, 5, 5, 4, 4, 5, 5],
})

STOP_WORDS = {
    "a", "an", "the", "and", "or", "in", "on", "of", "to", "is", "by",
    "with", "his", "her", "their", "who", "for", "at", "from", "into",
}


# ---------------------------------------------------------------------------
# 2. TINY TF-IDF + COSINE SIMILARITY UTILITIES (pure numpy, no sklearn)
# ---------------------------------------------------------------------------

def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z]+", text.lower())
    return [w for w in words if w not in STOP_WORDS]


def build_tfidf_matrix(documents: list[str]) -> np.ndarray:
    """Returns an (n_docs x n_terms) TF-IDF matrix."""
    tokenized = [tokenize(doc) for doc in documents]
    vocab = sorted({word for doc in tokenized for word in doc})
    vocab_index = {word: i for i, word in enumerate(vocab)}
    n_docs, n_terms = len(documents), len(vocab)

    tf = np.zeros((n_docs, n_terms))
    for i, words in enumerate(tokenized):
        counts = Counter(words)
        total = max(len(words), 1)
        for word, count in counts.items():
            tf[i, vocab_index[word]] = count / total

    # document frequency -> idf (smoothed, like sklearn's default)
    df = np.count_nonzero(tf > 0, axis=0)
    idf = np.log((1 + n_docs) / (1 + df)) + 1

    tfidf = tf * idf
    return tfidf


def cosine_similarity_matrix(matrix: np.ndarray) -> np.ndarray:
    """Pairwise cosine similarity between all rows of `matrix`."""
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1e-10  # avoid divide-by-zero for empty rows
    normalized = matrix / norms
    return normalized @ normalized.T


# ---------------------------------------------------------------------------
# 3. CONTENT-BASED FILTERING
# ---------------------------------------------------------------------------

class ContentBasedRecommender:
    """Recommends items similar to ones the user already liked,
    based on text features (genres + description)."""

    def __init__(self, items: pd.DataFrame, text_cols: list[str]):
        self.items = items.reset_index(drop=True)
        self.items["combined_text"] = self.items[text_cols].agg(" ".join, axis=1)

        tfidf_matrix = build_tfidf_matrix(self.items["combined_text"].tolist())
        self.similarity = cosine_similarity_matrix(tfidf_matrix)

        self._id_to_idx = {mid: i for i, mid in enumerate(self.items["movie_id"])}

    def recommend(self, liked_movie_id: int, top_n: int = 5) -> pd.DataFrame:
        idx = self._id_to_idx[liked_movie_id]
        scores = list(enumerate(self.similarity[idx]))
        scores = sorted(scores, key=lambda x: x[1], reverse=True)
        scores = [s for s in scores if s[0] != idx][:top_n]

        result = self.items.iloc[[i for i, _ in scores]][["movie_id", "title", "genres"]].copy()
        result["score"] = [round(float(s), 3) for _, s in scores]
        return result.reset_index(drop=True)


# ---------------------------------------------------------------------------
# 4. COLLABORATIVE FILTERING (item-based, using rating matrix)
# ---------------------------------------------------------------------------

class CollaborativeRecommender:
    """Recommends items liked by users with similar taste,
    using an item-item similarity matrix built from user ratings."""

    def __init__(self, ratings: pd.DataFrame, items: pd.DataFrame):
        self.items = items
        self.matrix = ratings.pivot_table(
            index="user_id", columns="movie_id", values="rating"
        ).fillna(0)

        sim = cosine_similarity_matrix(self.matrix.T.to_numpy())
        self.item_similarity = pd.DataFrame(
            sim, index=self.matrix.columns, columns=self.matrix.columns
        )

    def recommend(self, user_id: int, top_n: int = 5) -> pd.DataFrame:
        if user_id not in self.matrix.index:
            raise ValueError(f"User {user_id} has no ratings on file.")

        user_ratings = self.matrix.loc[user_id]
        rated = user_ratings[user_ratings > 0]

        scores = pd.Series(0.0, index=self.matrix.columns)
        for movie_id, rating in rated.items():
            scores += self.item_similarity[movie_id] * rating
        scores = scores.drop(index=rated.index)

        top = scores.sort_values(ascending=False).head(top_n)
        result = self.items[self.items["movie_id"].isin(top.index)][["movie_id", "title", "genres"]].copy()
        result["score"] = result["movie_id"].map(lambda m: round(float(top[m]), 3))
        return result.sort_values("score", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 5. HYBRID RECOMMENDER
# ---------------------------------------------------------------------------

class HybridRecommender:
    """Blends content-based and collaborative scores.

    weight_cf: weight given to collaborative filtering (0-1).
    The remainder (1 - weight_cf) is given to content-based similarity
    against the user's highest-rated movie.
    """

    def __init__(self, content_model: ContentBasedRecommender,
                 collab_model: CollaborativeRecommender):
        self.content_model = content_model
        self.collab_model = collab_model

    def recommend(self, user_id: int, top_n: int = 5, weight_cf: float = 0.6) -> pd.DataFrame:
        collab_df = self.collab_model.recommend(user_id, top_n=10)

        user_ratings = self.collab_model.matrix.loc[user_id]
        top_liked_movie = user_ratings.idxmax()
        content_df = self.content_model.recommend(top_liked_movie, top_n=10)

        merged = pd.merge(
            collab_df[["movie_id", "title", "genres", "score"]].rename(columns={"score": "cf_score"}),
            content_df[["movie_id", "score"]].rename(columns={"score": "cb_score"}),
            on="movie_id", how="outer",
        ).fillna(0)

        merged["title"] = merged["title"].fillna(
            merged["movie_id"].map(self.content_model.items.set_index("movie_id")["title"])
        )
        merged["genres"] = merged["genres"].fillna(
            merged["movie_id"].map(self.content_model.items.set_index("movie_id")["genres"])
        )

        merged["final_score"] = (weight_cf * merged["cf_score"]) + ((1 - weight_cf) * merged["cb_score"])
        return merged.sort_values("final_score", ascending=False).head(top_n)[
            ["movie_id", "title", "genres", "final_score"]
        ].reset_index(drop=True)


# ---------------------------------------------------------------------------
# 6. DEMO
# ---------------------------------------------------------------------------

def main():
    print("=" * 70)
    print("CONTENT-BASED: Movies similar to 'The Matrix'")
    print("=" * 70)
    content_model = ContentBasedRecommender(MOVIES, text_cols=["genres", "description"])
    print(content_model.recommend(liked_movie_id=1, top_n=5))

    print("\n" + "=" * 70)
    print("COLLABORATIVE FILTERING: Recommendations for User 1")
    print("=" * 70)
    collab_model = CollaborativeRecommender(RATINGS, MOVIES)
    print(collab_model.recommend(user_id=1, top_n=5))

    print("\n" + "=" * 70)
    print("HYBRID: Recommendations for User 1 (60% collaborative, 40% content)")
    print("=" * 70)
    hybrid_model = HybridRecommender(content_model, collab_model)
    print(hybrid_model.recommend(user_id=1, top_n=5, weight_cf=0.6))


if __name__ == "__main__":
    main()
