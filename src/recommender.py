"""Item-based collaborative filtering on binary purchases."""
import argparse
import json

import joblib
import numpy as np
import pandas as pd
from scipy import sparse

from src.config import MODELS_DIR, PROCESSED_DIR, REPORTS_DIR

CUTOFF = pd.Timestamp("2011-09-09")  # last three months are the test period
NEIGHBOURS = 50                      # fixed before testing, not tuned on the test set
K = 10


class ItemRecommender:
    """Cosine similarity between products, with a popularity fallback."""

    def fit(self, interactions: pd.DataFrame, neighbours: int = NEIGHBOURS) -> "ItemRecommender":
        pairs = interactions[["CustomerID", "StockCode"]].drop_duplicates()
        if pairs.empty or pairs.isna().any().any():
            raise ValueError("Expected non-empty customer-product interactions without missing IDs.")
        if neighbours < 1:
            raise ValueError("neighbours must be positive.")
        u, users = pd.factorize(pairs["CustomerID"])
        i, items = pd.factorize(pairs["StockCode"])
        self.users = pd.Index(users.astype(int))
        self.items = pd.Index(items.astype(str))
        self.matrix = sparse.csr_matrix((np.ones(len(pairs), dtype=np.float32), (u, i)))
        buyers = np.asarray(self.matrix.sum(axis=0)).ravel()
        normed = self.matrix @ sparse.diags(1 / np.sqrt(buyers))
        similarity = (normed.T @ normed).toarray().astype(np.float32)  # items x items only
        np.fill_diagonal(similarity, 0)
        # Keep only the strongest neighbours of each item.
        if similarity.shape[1] > neighbours:
            drop = np.argpartition(-similarity, neighbours, axis=1)[:, neighbours:]
            np.put_along_axis(similarity, drop, 0, axis=1)
        self.similarity = sparse.csr_matrix(similarity)
        self.popular = np.argsort(-buyers, kind="stable")
        return self

    def popular_items(self, n: int = K, exclude: set | None = None) -> list[str]:
        exclude = exclude or set()
        return [self.items[j] for j in self.popular if self.items[j] not in exclude][:n]

    def similar_products(self, stock_code: str, n: int = K) -> list[str]:
        code = str(stock_code).strip().upper()
        if code not in self.items:
            raise KeyError(f"Unknown product code: {code}")
        row = self.similarity[self.items.get_loc(code)].toarray().ravel()
        best = np.argsort(-row, kind="stable")[:n]
        return [self.items[j] for j in best if row[j] > 0]

    def recommend(self, customer_id: int, n: int = K, exclude_bought: bool = True) -> list[str]:
        """Unknown customers get popular products (cold start)."""
        if customer_id not in self.users:
            return self.popular_items(n)
        history = self.matrix[self.users.get_loc(customer_id)]
        scores = (history @ self.similarity.T).toarray().ravel()
        bought = history.indices
        if exclude_bought:
            scores[bought] = 0
        result = [self.items[j] for j in np.argsort(-scores, kind="stable")[:n] if scores[j] > 0]
        if len(result) < n:  # top up with popular items
            skip = set(result) | (set(self.items[bought]) if exclude_bought else set())
            result += self.popular_items(n - len(result), skip)
        return result


def time_split(df: pd.DataFrame, cutoff: pd.Timestamp = CUTOFF) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Train strictly before the cutoff, test from the cutoff onward."""
    return df[df["InvoiceDate"] < cutoff], df[df["InvoiceDate"] >= cutoff]


def ranking_metrics(recommended: list, relevant: set, k: int = K) -> dict[str, float]:
    if k <= 0 or not relevant:
        raise ValueError("k must be positive and relevant products must not be empty.")
    hits = [1 if item in relevant else 0 for item in recommended[:k]]
    dcg = sum(h / np.log2(r + 2) for r, h in enumerate(hits))
    ideal = sum(1 / np.log2(r + 2) for r in range(min(k, len(relevant))))
    return {"precision": sum(hits) / k, "recall": sum(hits) / len(relevant),
            "hit_rate": float(any(hits)), "ndcg": float(dcg / ideal)}


def evaluate(model: ItemRecommender, test: pd.DataFrame, new_only: bool) -> pd.DataFrame:
    """Score model and popularity baseline for the same customers and filters."""
    truth = test.groupby("CustomerID")["StockCode"].agg(set)
    scores = {"item_cf": [], "popularity": []}
    seen = {"item_cf": set(), "popularity": set()}
    for user, relevant in truth.items():
        if user not in model.users:
            continue  # cold-start users are reported separately
        bought = set(model.items[model.matrix[model.users.get_loc(user)].indices])
        if new_only:
            relevant = relevant - bought
        if not relevant:
            continue
        lists = {"item_cf": model.recommend(user, K, exclude_bought=new_only),
                 "popularity": model.popular_items(K, bought if new_only else None)}
        for name, items in lists.items():
            scores[name].append(ranking_metrics(items, relevant))
            seen[name].update(items)
    rows = []
    for name, values in scores.items():
        mean = pd.DataFrame(values).mean().to_dict()
        rows.append({"protocol": "new items only" if new_only else "repeats allowed",
                     "model": name, "users": len(values), **mean,
                     "coverage": len(seen[name]) / len(model.items)})
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cutoff", default=str(CUTOFF.date()), help="First date in the test set (YYYY-MM-DD).")
    args = parser.parse_args()
    data = pd.read_pickle(PROCESSED_DIR / "interactions.pkl.gz")
    data["CustomerID"] = data["CustomerID"].astype(int)
    data["StockCode"] = data["StockCode"].astype(str)
    train, test = time_split(data, pd.Timestamp(args.cutoff))
    if train.empty or test.empty:
        raise ValueError("The cutoff must leave both training and test interactions.")
    model = ItemRecommender().fit(train)
    results = pd.concat([evaluate(model, test, True), evaluate(model, test, False)])
    results.round(4).to_csv(REPORTS_DIR / "recommender_evaluation.csv", index=False)
    print(results.round(4).to_string(index=False))
    test_users = set(test["CustomerID"])
    print("cold-start test users:", len(test_users - set(model.users)), "of", len(test_users))

    final = ItemRecommender().fit(data)  # refit on everything for the application
    sales = pd.read_pickle(PROCESSED_DIR / "sales.pkl.gz")
    names = sales.drop_duplicates("StockCode").set_index("StockCode")["Description"].to_dict()
    MODELS_DIR.mkdir(exist_ok=True)
    joblib.dump({"model": final, "names": names}, MODELS_DIR / "recommender.joblib")

    ranked_users = data["CustomerID"].value_counts().index
    user = int(ranked_users[min(10, len(ranked_users) - 1)])
    example_code = "22423" if "22423" in final.items else final.items[0]
    example = {
        f"similar_to_{example_code}": [names.get(c, c) for c in final.similar_products(example_code, 5)],
        f"for_customer_{user}": [names.get(c, c) for c in final.recommend(user, 5)],
        "new_customer": [names.get(c, c) for c in final.popular_items(5)]}
    (REPORTS_DIR / "recommendation_examples.json").write_text(json.dumps(example, indent=2))
    print(json.dumps(example, indent=1))


if __name__ == "__main__":
    # Import through the package so the pickled class path is src.recommender.
    from src.recommender import main as run
    run()
