"""日本AI企業のCCCと構成要素にもとづくクラスタリング."""

import warnings
from pathlib import Path

import japanize_matplotlib  # noqa: F401
import matplotlib.pyplot as plt
import polars as pl
import yaml
from IPython.display import display
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler


def main() -> None:
    """CCCと構成要素を標準化してK-meansで分類し、PCA図を出力する。

    Returns
    -------
    None
        値は返さない。クラスタ件数と可視化画像を出力する。
    """
    warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

    project_root = Path(__file__).resolve().parents[1]
    with (project_root / "settings" / "config.yaml").open(
        "r", encoding="utf-8"
    ) as file:
        config = yaml.safe_load(file)

    input_path = project_root / config["input_data"]
    output_dir = project_root / config["output_dir"].lstrip("/\\")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / config["cluster_viz_png"]
    print(input_path)
    print(f"output_path: {output_path}")

    columns = [
        "企業名",
        "売上債権回転期間",
        "棚卸資産回転期間",
        "支払債務回転期間",
        "CCC",
    ]
    df = pl.read_excel(
        input_path,
        sheet_name=config["sheet_name"],
        columns=columns,
        engine="openpyxl",
    )
    print(f"読み込みデータ: {df.shape}")
    display(df.head())

    feature_columns = [
        "売上債権回転期間",
        "棚卸資産回転期間",
        "支払債務回転期間",
        "CCC",
    ]
    features = df.select(feature_columns)
    print("特徴量データ", features.shape)

    scaled_features = StandardScaler().fit_transform(features.to_numpy())
    print("特徴量データ_標準化後", scaled_features.shape)

    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(scaled_features)
    df = df.with_columns(pl.Series("cluster", clusters))
    print(df.group_by("cluster").len().sort("cluster"))

    pca_coordinates = PCA(n_components=2).fit_transform(scaled_features)
    cluster_labels = df.get_column("cluster").to_numpy()
    plt.figure(figsize=(8, 6))
    for cluster in range(3):
        cluster_mask = cluster_labels == cluster
        plt.scatter(
            pca_coordinates[cluster_mask, 0],
            pca_coordinates[cluster_mask, 1],
            label=f"Cluster {cluster}",
        )

    plt.xlabel("PCA 1")
    plt.ylabel("PCA 2")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    print(f"画像を保存しました: {output_path}")
    plt.show()
    display(df)


if __name__ == "__main__":
    main()
