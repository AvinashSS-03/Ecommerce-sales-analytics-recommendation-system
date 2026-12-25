"""Phase 7: K-Means segmentation. Unsupervised, so there is no accuracy score."""
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from src.config import FIGURES_DIR, MODELS_DIR, PROCESSED_DIR, RANDOM_STATE, REPORTS_DIR

FEATURES = ["Recency", "Frequency", "Monetary"]
# Business choice; see reports/cluster_selection.csv for the evidence.
N_CLUSTERS = 4


def make_pipeline(k: int, seed: int = RANDOM_STATE) -> Pipeline:
    """log1p reduces skew, scaling gives the features equal weight."""
    return Pipeline([("log", FunctionTransformer(np.log1p)),
                     ("scale", StandardScaler()),
                     ("kmeans", KMeans(n_clusters=k, n_init=10, random_state=seed))])


def compare_k(x: pd.DataFrame, repeats: int = 20) -> pd.DataFrame:
    """Inertia, silhouette and bootstrap stability for each K."""
    rows = []
    rng = np.random.default_rng(RANDOM_STATE)
    for k in range(2, 9):
        model = make_pipeline(k).fit(x)
        labels = model.predict(x)
        scores = []
        for i in range(repeats):
            sample = x.iloc[rng.integers(0, len(x), len(x))]
            other = make_pipeline(k, seed=i).fit(sample).predict(x)
            scores.append(adjusted_rand_score(labels, other))
        rows.append({"k": k, "inertia": model["kmeans"].inertia_,
                     "silhouette": silhouette_score(model[:-1].transform(x), labels),
                     "stability_ari": np.mean(scores), "smallest_cluster": np.bincount(labels).min()})
    return pd.DataFrame(rows)


def name_clusters(profile: pd.DataFrame) -> dict[int, str]:
    """Name by observed behaviour: rank by spend, then split the middle by recency."""
    order = profile["avg_monetary"].sort_values(ascending=False).index.tolist()
    names = {order[0]: "High-value loyal", order[-1]: "Lapsed low-value"}
    middle = sorted(order[1:-1], key=lambda c: profile.loc[c, "avg_recency"])
    names.update(zip(middle, ["Recent low-spend", "Mid-value regulars"]))
    return names


def main() -> None:
    rfm = pd.read_csv(PROCESSED_DIR / "rfm.csv", index_col="CustomerID")
    x = rfm[FEATURES]
    comparison = compare_k(x)
    comparison.round(3).to_csv(REPORTS_DIR / "cluster_selection.csv", index=False)
    print(comparison.round(3).to_string(index=False))

    model = make_pipeline(N_CLUSTERS).fit(x)
    rfm["cluster"] = model.predict(x)
    profile = rfm.groupby("cluster").agg(
        customers=("Recency", "size"), avg_recency=("Recency", "mean"),
        avg_frequency=("Frequency", "mean"), avg_monetary=("Monetary", "mean"),
        median_recency=("Recency", "median"), median_frequency=("Frequency", "median"),
        median_monetary=("Monetary", "median"), revenue=("Monetary", "sum"))
    profile["revenue_share_pct"] = 100 * profile["revenue"] / profile["revenue"].sum()
    names = name_clusters(profile)
    rfm["segment"] = rfm["cluster"].map(names)
    profile.insert(0, "segment", profile.index.map(names))
    print(profile.round(1).to_string())
    profile.round(2).to_csv(REPORTS_DIR / "segment_profile.csv", index=False)
    rfm.to_csv(PROCESSED_DIR / "customer_segments.csv")
    MODELS_DIR.mkdir(exist_ok=True)
    joblib.dump({"pipeline": model, "names": names}, MODELS_DIR / "segmentation.joblib")

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
    axes[0].plot(comparison["k"], comparison["inertia"], marker="o")
    axes[0].set_title("Elbow (inertia)")
    axes[1].plot(comparison["k"], comparison["silhouette"], marker="o")
    axes[1].set_title("Silhouette")
    for name, group in rfm.groupby("segment"):
        axes[2].scatter(group["Recency"], group["Monetary"], s=5, label=name)
    axes[2].set(yscale="log", xlabel="Recency (days)", ylabel="Monetary", title="Segments")
    axes[2].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "clustering.png", dpi=100)


if __name__ == "__main__":
    main()
