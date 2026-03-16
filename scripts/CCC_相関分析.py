# %% [markdown]
# # 日本AI企業におけるCCCと収益指標の相関分析
# %%
import os
import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# from scipy import stats
import statsmodels.api as sm
import yaml
from IPython.display import display
from statsmodels.stats.outliers_influence import variance_inflation_factor

# notebooks の 1つ上の階層
project_root = Path("../")
sys.path.append(os.path.abspath(project_root))
# 自作モジュールのインポート
from modules.plot import scatter_with_year_color

warnings.filterwarnings("ignore")
# import japanize_matplotlib
# %% [markdown]
# ### 設定ファイルの読み込み
# %%
with open(f"{project_root}/settings/cofig.yaml", "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

# input path
fp_input = project_root / config["fp_input"]
print(f"input_path: {fp_input}")
# output dir
output_dir = f"{project_root}{config['output_dir']}"
# 出力ディレクトリの作成
if not os.path.exists(output_dir + "/相関分析"):
    os.makedirs(output_dir + "/相関分析")
output_dir = output_dir + "/相関分析"
print(f"output_dir: {output_dir}/")
desc_stats_csv = config["desc_stats_csv"]
# %% [markdown]
# ### データの読み込み
# %%
df = pd.read_excel(fp_input)

# 収益指標を%表示に変換
df["ROA"] = df["ROA"] * 100
df["ROE"] = df["ROE"] * 100
print("データ件数", df.shape)
display(df.head())
# %% [markdown]
# ### 統計量の算出
# %%
cols = ["CCC", "ROA", "ROE", "総資産", "売上高"]
df_stats = df[cols].describe(percentiles=[0.25, 0.5, 0.75])
display(df_stats)

# 出力
print(output_dir + "/" + desc_stats_csv)
df_stats.to_csv(output_dir + "/" + desc_stats_csv, encoding="utf-8-sig")

# 2024年度のみ
df_2024 = df[df["年度"] == 2024]
df_stats_2024 = df_2024[cols].describe(percentiles=[0.25, 0.5, 0.75])
print("【2024年度のみ】")
display(df_stats_2024)
# 出力
desc_stats_2024_csv = config["desc_stats_2024_csv"]
df_stats_2024.to_csv(output_dir + "/" + desc_stats_2024_csv, encoding="utf-8-sig")
print(output_dir + "/" + desc_stats_2024_csv)
# %% [markdown]
# ### ピアソンの相関係数
# - CCCと各指標のピアソンの相関係数を算出
# - 収益指標: ROA, ROE
# - 事業規模: 総資産, 売上高
# %%
df_corr = df[cols].corr(method="pearson")
display(df_corr)

# CCCとの相関だけ抜粋して見やすく
print("\n【CCCとの相関】")
ccc_corr = df_corr.loc["CCC", :]
print(ccc_corr)
# テキストで出力
fp_ccc_corr = config["fp_ccc_corr"]
with open(output_dir + "/" + fp_ccc_corr, "w", encoding="utf-8-sig") as f:
    f.write("CCCとのピアソンの相関係数\n")
    f.write(ccc_corr.to_string())

# 2024年度のみ
df_corr_2024 = df_2024[cols].corr(method="pearson")
print("\n【2024年度のみ】")
display(df_corr_2024)
# CCCとの相関だけ抜粋して見やすく
print("\n【2024年度のみ CCCとの相関】")
ccc_corr_2024 = df_corr_2024.loc["CCC", :]
print(ccc_corr_2024)
# テキストで出力
fp_ccc_corr_2024 = config["fp_ccc_corr_2024"]
with open(output_dir + "/" + fp_ccc_corr_2024, "w", encoding="utf-8-sig") as f:
    f.write("2024年度のみ CCCとのピアソンの相関係数\n")
    f.write(ccc_corr_2024.to_string())

# %% [markdown]
# #### 可視化
# %%
scatter_with_year_color(df, "CCC", "ROA", "CCC vs ROA（2020〜2024）")
# 出力
ccc_roa_png = config["ccc_roa_png"]
plt.savefig(output_dir + "/" + ccc_roa_png, dpi=300, bbox_inches="tight")
plt.show()

scatter_with_year_color(df, "CCC", "ROE", "CCC vs ROE（2020〜2024）")
# 出力
ccc_roe_png = config["ccc_roe_png"]
plt.savefig(output_dir + "/" + ccc_roe_png, dpi=300, bbox_inches="tight")
plt.show()

# %% [markdown]
# #### 2024年度のみ可視化
# %% [markdown]
# ##### ROA
# %%
plt.figure(figsize=(6, 4))
sns.regplot(
    data=df_2024,
    x="CCC",
    y="ROA",
    scatter_kws={"alpha": 0.7},
    line_kws={"color": "red"},
)
# 出力
ccc_roa_2024_png = config["ccc_roa_2024_png"]
plt.savefig(output_dir + "/" + ccc_roa_2024_png, dpi=300, bbox_inches="tight")
plt.show()
# %% [markdown]
# ##### ROE
# %%
plt.figure(figsize=(6, 4))
sns.regplot(
    data=df_2024,
    x="CCC",
    y="ROE",
    scatter_kws={"alpha": 0.7},
    line_kws={"color": "red"},
)
# 出力
ccc_roe_2024_png = config["ccc_roe_2024_png"]
plt.savefig(output_dir + "/" + ccc_roe_2024_png, dpi=300, bbox_inches="tight")
plt.show()
# %% [markdown]
# ### 外れ値を除外した相関比較（2024年度）
# - CCCの上位1%（99パーセンタイル）を外れ値とみなす
# %%
# 分位数ベースで外れ値を判定（上位1%の閾値）
ccc_thr = df_2024["CCC"].quantile(0.99)
# 外れ値フラグ
outlier_mask = df_2024["CCC"] > ccc_thr

# （確認）どの企業・年度が外れ値になっているか
print("外れ値候補（分位数ベース）:")
print(df_2024.loc[outlier_mask, ["企業名", "年度", "CCC"]])
# %%
# 外れ値ありデータ／外れ値除去データ
df_with = df_2024.copy()
print(f"外れ値ありデータ件数: {df_with.shape[0]}")
df_without = df_2024.loc[~outlier_mask].copy()
print(f"外れ値除去データ件数: {df_without.shape[0]}")
# %% [markdown]
# #### ピアソンの相関係数再算出
# %%
corr_with = df_with[cols].corr(method="pearson")
corr_without = df_without[cols].corr(method="pearson")

print("【外れ値を含む相関行列】")
display(corr_with)
print("\n【外れ値を除いた相関行列】")
display(corr_without)
# %%
# 比較しやすいように、縦方向に結合して一つの表にしておく
corr_compare = pd.concat({"全体": corr_with, "外れ値除外": corr_without}, axis=0)
print("\n【外れ値あり/なし 相関比較】")
display(corr_compare)
# %%
# 出力
fp_corr_compare = config["fp_corr_compare_2024"]
corr_compare.to_csv(output_dir + "/" + fp_corr_compare, encoding="utf-8-sig")
# %% [markdown]
# #### 可視化比較
# %% [markdown]
# ##### ROA
# %%
print("外れ値あり")
plt.figure(figsize=(6, 4))
sns.regplot(
    data=df_2024,
    x="CCC",
    y="ROA",
    scatter_kws={"alpha": 0.7},
    line_kws={"color": "red"},
)

print("外れ値除去後")
plt.figure(figsize=(6, 4))
sns.regplot(
    data=df_without,
    x="CCC",
    y="ROA",
    scatter_kws={"alpha": 0.7},
    line_kws={"color": "red"},
)
plt.ylim(-25, 30)
plt.yticks(np.arange(-20, 26, 5))
# 出力
fp_roa_compare_2024 = config["fp_ccc_roa_compare_2024"]
plt.savefig(output_dir + "/" + fp_roa_compare_2024, dpi=300, bbox_inches="tight")
plt.show()
# %% [markdown]
# ##### ROE
# %%
print("外れ値あり")
plt.figure(figsize=(6, 4))
sns.regplot(
    data=df_2024,
    x="CCC",
    y="ROE",
    scatter_kws={"alpha": 0.7},
    line_kws={"color": "red"},
)
print("外れ値除去後")
plt.figure(figsize=(6, 4))
sns.regplot(
    data=df_without,
    x="CCC",
    y="ROE",
    scatter_kws={"alpha": 0.7},
    line_kws={"color": "red"},
)
plt.ylim(-50, 50)
plt.yticks(np.arange(-60, 51, 20))
# 出力
fp_roe_compare_2024 = config["fp_ccc_roe_compare_2024"]
plt.savefig(output_dir + "/" + fp_roe_compare_2024, dpi=300, bbox_inches="tight")
plt.show()
# %%
display(df_without)
# %% [markdown]
# ### 重回帰分析: CCCがROAに与える影響の確認

# %% [markdown]
# #### 外れ値の企業は除く
# %%
print("外れ値除外前", df.shape)
df_without_all = df[df["企業名"] != "SREホールディングス株式会社"].copy()
df_without_all.shape
print("外れ値除外後", df_without_all.shape)
# %%
# 対数変換（総資産と売上高のみ）
df_without_all["log_総資産"] = np.log(df_without_all["総資産"])
df_without_all["log_売上高"] = np.log(df_without_all["売上高"])

# 説明変数と目的変数の設定
# X = df_without_all[['CCC', 'log_総資産', 'log_売上高']]
X = df_without_all[["CCC", "総資産", "売上高"]]
print(X.shape)
y = df_without_all["ROA"]
print(y.shape)

# 定数項を追加
X = sm.add_constant(X)
display(X.head())
# %%
# 回帰分析の実行
# 通常のOLS
model = sm.OLS(y, X)
results = model.fit()

# 結果の表示
display(results.summary())
# %%
# クラスター標準誤差（企業レベルでクラスタリング）
results_cluster = model.fit(
    cov_type="cluster", cov_kwds={"groups": df_without_all["企業名"]}
)

# %%
print("=" * 80)
print("通常の標準誤差")
print("=" * 80)
display(results.summary())

print("\n" + "=" * 80)
print("クラスター標準誤差（企業レベル）")
print("=" * 80)
display(results_cluster.summary())

# %% [markdown]
# #### VIFの確認
# %%
# VIFの計算
vif_data = pd.DataFrame()
vif_data["変数"] = ["CCC", "総資産", "売上高"]
vif_data["VIF"] = [variance_inflation_factor(X.values, i + 1) for i in range(3)]
print("\n" + "=" * 80)
print("VIF（多重共線性の確認）")
print("=" * 80)
print(vif_data)
# %%
# サマリーをテキストファイルに出力
# 1. 通常の標準誤差版
ccc_roa_results_txt = config["ccc_roa_results_txt"]
with open(output_dir + "/" + ccc_roa_results_txt, "w", encoding="utf-8-sig") as f:
    f.write("重回帰分析結果\n")
    f.write("=" * 80 + "\n")
    f.write("目的変数: ROA\n")
    f.write("説明変数: CCC, 総資産, 売上高\n")
    f.write("サンプル数: {}\n".format(results.nobs))
    f.write("=" * 80 + "\n\n")
    f.write(str(results.summary()))

# 2. クラスター標準誤差版
ccc_roa_results_txt_cluster = config["ccc_roa_results_cluster.txt"]
with open(
    output_dir + "/" + ccc_roa_results_txt_cluster, "w", encoding="utf-8-sig"
) as f:
    f.write("重回帰分析結果（クラスター標準誤差）\n")
    f.write("=" * 80 + "\n")
    f.write("目的変数: ROA\n")
    f.write("説明変数: CCC, 総資産, 売上高\n")
    f.write("サンプル数: {}\n".format(results_cluster.nobs))
    f.write("=" * 80 + "\n\n")
    f.write(str(results_cluster.summary()))
# %% [markdown]
# #### 係数と統計量の表をExcelに出力
# %%
# 回帰係数の詳細情報を取得
coef_table = pd.DataFrame(
    {
        "変数名": ["定数項", "CCC", "総資産", "売上高"],
        "係数": results.params.values,
        "標準誤差（通常）": results.bse.values,
        "P値（通常）": results.pvalues.values,
        "標準誤差（クラスター）": results_cluster.bse.values,
        "P値（クラスター）": results_cluster.pvalues.values,
        "信頼区間下限(2.5%)": results.conf_int()[0].values,
        "信頼区間上限(97.5%)": results.conf_int()[1].values,
    }
)
print("回帰係数の詳細情報")
display(coef_table)
# モデル全体の統計量
model_stats = pd.DataFrame(
    {
        "指標": [
            "決定係数(R²)",
            "自由度調整済み決定係数(Adj. R²)",
            "F統計量",
            "F統計量のP値",
            "AIC",
            "BIC",
            "標準誤差",
            "サンプルサイズ",
        ],
        "値": [
            results.rsquared,
            results.rsquared_adj,
            results.fvalue,
            results.f_pvalue,
            results.aic,
            results.bic,
            (results.mse_resid**0.5),
            results.nobs,
        ],
    }
)
print("モデル全体の統計量")
display(model_stats)
# %%
# Excelファイルに複数シートで出力
ccc_roa_results_xlsx = config["ccc_roa_results_xlsx"]
with pd.ExcelWriter(
    output_dir + "/" + ccc_roa_results_xlsx, engine="openpyxl"
) as writer:
    coef_table.to_excel(writer, sheet_name="回帰係数", index=False)
    model_stats.to_excel(writer, sheet_name="モデル統計量", index=False)
    vif_data.to_excel(writer, sheet_name="VIF", index=False)

print("\n" + "=" * 80)
print("ファイル出力完了")
print("- 回帰分析結果_サマリー.txt")
print("- 回帰分析結果_係数表.xlsx")
print("=" * 80)
# %%
