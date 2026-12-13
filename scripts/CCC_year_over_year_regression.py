"""
日本AI企業のキャッシュ・コンバージョン・サイクル（CCC）の年次変化に関する回帰分析スクリプト
"""

import warnings
from pathlib import Path

import polars as pl
import statsmodels.api as sm
import yaml


def prepare_regression_data(frame: pl.DataFrame) -> pl.DataFrame:
    """企業別の連続年度差分を作り、回帰に使える有限値の行を返す。

    売上高と総資産を対数変換し、ROAをパーセントに変換してから前年差を計算する。
    年度差が1年でない行と、差分にnull、NaN、無限大を含む行は除外する。

    Parameters
    ----------
    frame : polars.DataFrame
        「企業名」「年度」「CCC」「総資産」「売上高」「ROA」を含む元データ。

    Returns
    -------
    polars.DataFrame
        連続年度の有限な差分と、回帰用の目的変数・説明変数列を含むデータ。
    """
    df = frame.sort(["企業名", "年度"]).with_columns(
        pl.col("年度").diff().over("企業名").alias("Δ年度"),
        pl.col("総資産").log(),
        pl.col("売上高").log(),
        (pl.col("ROA") * 100).alias("ROA"),
    )
    df = df.with_columns(
        pl.col("CCC").diff().over("企業名").alias("ΔCCC"),
        pl.col("総資産").diff().over("企業名").alias("Δ総資産"),
        pl.col("売上高").diff().over("企業名").alias("Δ売上高"),
        pl.col("ROA").diff().over("企業名").alias("ΔROA"),
    )

    required_columns = ["ΔCCC", "Δ売上高", "Δ総資産", "ΔROA"]
    valid_rows = (pl.col("Δ年度") == 1) & pl.all_horizontal(
        [pl.col(column).is_finite().fill_null(False) for column in required_columns]
    )
    return df.filter(valid_rows).with_columns(
        pl.col("ΔROA").alias("d_roa"),
        pl.col("Δ売上高").alias("d_sales"),
        pl.col("Δ総資産").alias("d_asset"),
        pl.col("ΔCCC").alias("d_ccc"),
    )


def main() -> None:
    """前年差データを用いてROAの重回帰分析を実行し、結果を表示する。

    Returns
    -------
    None
        値は返さない。回帰統計量と係数の解釈を標準出力に表示する。
    """
    warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

    project_root = Path(__file__).resolve().parents[1]
    with (project_root / "settings" / "config.yaml").open(
        "r", encoding="utf-8"
    ) as file:
        config = yaml.safe_load(file)

    input_path = project_root / config["fp_input"]
    df = pl.read_excel(input_path, sheet_id=1, engine="openpyxl")

    print("データ件数:", df.shape)
    print(df.head())
    print("データ型:", df.schema)
    assert df.schema["CCC"].is_numeric()
    print("欠損値の確認:")
    print(df.null_count())

    required_columns = ["ΔCCC", "Δ売上高", "Δ総資産", "ΔROA"]
    df_reg = prepare_regression_data(df)

    print("回帰分析用データ:")
    print(df_reg.select(["企業名", "年度", "Δ年度", *required_columns]).head())
    print(df_reg.select(required_columns).describe())

    parameter_names = ["const", "d_sales", "d_asset", "d_ccc"]
    y = df_reg.get_column("d_roa").to_numpy()
    x = sm.add_constant(
        df_reg.select(["d_sales", "d_asset", "d_ccc"]).to_numpy(),
        has_constant="add",
    )
    result = sm.OLS(y, x).fit()
    print(result.summary(yname="d_roa", xname=parameter_names))

    for label, values in (
        ("係数", result.params),
        ("p値", result.pvalues),
        ("標準誤差", result.bse),
        ("t値", result.tvalues),
    ):
        for name, value in zip(parameter_names, values):
            print(f"{name} の{label}: {value}")

    ccc_index = parameter_names.index("d_ccc")
    ccc_coef = result.params[ccc_index]
    ccc_pval = result.pvalues[ccc_index]
    significance = "統計的に有意" if ccc_pval < 0.05 else "統計的に有意ではない"

    print("重回帰分析モデルの結果:")
    print(f"- CCCの係数: {ccc_coef:.6f}")
    print(f"- p値: {ccc_pval:.4f}")
    print(f"- {significance} (α=0.05)")
    print(
        "\n解釈: 売上高と総資産の前年差を一定としたとき、"
        f"CCCの前年差が1日増加すると、ROAの前年差は約{ccc_coef:.4f}"
        "パーセントポイント変化します。"
    )

    if ccc_coef < 0 and ccc_pval < 0.05:
        print(
            "→ 先行研究と整合的に、CCCの短縮が収益性向上に寄与することが示唆されます。"
        )
    elif ccc_coef > 0 and ccc_pval < 0.05:
        print("→ CCCの増加が収益性向上に寄与する結果となりました（先行研究と異なる）。")
    else:
        print("→ CCCとROAの間に統計的に有意な関係は見られませんでした。")


if __name__ == "__main__":
    main()
