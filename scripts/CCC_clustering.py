# %% [markdown]
# ## 日本AI企業のCCCと構成要素にもとづくクラスタリング
# %%
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from IPython.display import display
import japanize_matplotlib
import yaml
from pathlib import Path


# エクセルのアドオンによって出力されるWarningを無視
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")
# %% [markdown]
# ### 設定ファイルの読み込み
# %%
# notebooks の 1つ上の階層
project_root = Path("../")
with open(project_root / "settings/cofig.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

# input path
fp_input = project_root / config["input_data"]
print(fp_input)
# sheet name
sheet_name = config["sheet_name"]
# output_path
output_path = f"{project_root}{config["output_dir"]}/{config["cluster_viz_png"]}"
print(f"output_path: {output_path}")

# %% [markdown]
# ### データ読み込みと前処理
# %%
# 使用カラム
usecols = ['企業名',
           '売上債権回転期間',
           '棚卸資産回転期間',
           '支払債務回転期間',
           'CCC',
           ]
df = pd.read_excel(fp_input,
                   sheet_name=sheet_name,
                   usecols=usecols,
                   )
print(f"読み込みデータ: {df.shape}")
display(df.head())
# %%
# データ準備
use_cols = ["売上債権回転期間", "棚卸資産回転期間", "支払債務回転期間", "CCC"]
X = df[use_cols].copy()
print("特徴量データ", X.shape)
# %%
# データ標準化
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
print("特徴量データ_標準化後", X_scaled.shape)

# %%
display(df)
# %% [markdown]
# ### クラスタリングと可視化
# %%
# K-meansクラスタリング
kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
clusters = kmeans.fit_predict(X_scaled)
df["cluster"] = clusters
print(df["cluster"].value_counts())
# %% [markdown]
# ### クラスタリング結果のPCAによる可視化
# %%
# PCAによる次元削減
pca = PCA(n_components=2)
X_pca = pca.fit_transform(X_scaled)
X_pca.shape
# %%
# クラスタリング結果の可視化
plt.figure(figsize=(8, 6))
for c in range(3):
    plt.scatter(
        X_pca[df["cluster"] == c, 0],
        X_pca[df["cluster"] == c, 1],
        label=f"Cluster {c}"
    )

plt.xlabel("PCA 1")
plt.ylabel("PCA 2")
# plt.title("AI企業_CCCと構成要素に基づくクラスタリング(2024年度)")
plt.legend()
plt.tight_layout()

# 可視化結果の保存
plt.savefig(f"{output_path}")
print(f"画像を保存しました: {output_path}")
plt.show()
# %%
display(df)
# %%
