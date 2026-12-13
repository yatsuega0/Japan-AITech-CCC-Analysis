"""
日本AI企業におけるキャッシュ・コンバージョン・サイクル（CCC）と収益指標の相関分析スクリプト
"""

import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import japanize_matplotlib  # noqa: F401
import numpy as np
import polars as pl
import seaborn as sns
import statsmodels.api as sm
import yaml
from IPython.display import display
from openpyxl import Workbook
from statsmodels.stats.outliers_influence import variance_inflation_factor

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from modules.logging_config import configure_logging


def describe(frame: pl.DataFrame, columns: list[str]) -> pl.DataFrame:
    """指定した数値列の記述統計量をPolarsで算出する。

    Parameters
    ----------
    frame : polars.DataFrame
        統計量を算出するデータ。
    columns : list of str
        集計する数値列名。

    Returns
    -------
    polars.DataFrame
        count、mean、標準偏差、最小値、四分位数、最大値を列別にまとめた表。
    """
    statistics = ["count", "mean", "std", "min", "25%", "50%", "75%", "max"]
    expressions = []
    for column in columns:
        expressions.extend(
            [
                pl.col(column).count().alias(f"{column}_count"),
                pl.col(column).mean().alias(f"{column}_mean"),
                pl.col(column).std().alias(f"{column}_std"),
                pl.col(column).min().alias(f"{column}_min"),
                pl.col(column)
                .quantile(0.25, interpolation="linear")
                .alias(f"{column}_25%"),
                pl.col(column).median().alias(f"{column}_50%"),
                pl.col(column)
                .quantile(0.75, interpolation="linear")
                .alias(f"{column}_75%"),
                pl.col(column).max().alias(f"{column}_max"),
            ]
        )
    values = frame.select(expressions).row(0, named=True)
    return pl.DataFrame(
        {
            "統計量": statistics,
            **{
                column: [values[f"{column}_{stat}"] for stat in statistics]
                for column in columns
            },
        },
        schema_overrides={column: pl.Float64 for column in columns},
    )


def plot_year_scatter(
    frame: pl.DataFrame, x_column: str, y_column: str, title: str
) -> None:
    """年度別散布図に全期間の回帰直線を重ねて描画する。

    Parameters
    ----------
    frame : polars.DataFrame
        「年度」、x列、y列を含むデータ。
    x_column : str
        x軸に使う数値列名。
    y_column : str
        y軸に使う数値列名。
    title : str
        図のタイトル。

    Returns
    -------
    None
        値は返さない。作成した図は呼び出し側で保存・表示する。
    """
    plt.figure(figsize=(6, 4))
    years = sorted(frame.get_column("年度").unique().to_list())
    palette = sns.color_palette("tab10", len(years))
    for year, color in zip(years, palette):
        year_frame = frame.filter(pl.col("年度") == year)
        plt.scatter(
            year_frame.get_column(x_column).to_numpy(),
            year_frame.get_column(y_column).to_numpy(),
            color=color,
            alpha=0.7,
            label=str(year),
        )
    sns.regplot(
        x=frame.get_column(x_column).to_numpy(),
        y=frame.get_column(y_column).to_numpy(),
        scatter=False,
        color="black",
        line_kws={"linewidth": 2},
    )
    plt.xlabel(x_column)
    plt.ylabel(y_column)
    plt.title(title)
    plt.legend(title="年度")
    plt.grid(True)
    plt.tight_layout()


def save_excel_sheets(path: Path, sheets: dict[str, pl.DataFrame]) -> None:
    """Polarsの表を複数シートのExcelブックに書き出す。

    Parameters
    ----------
    path : pathlib.Path
        保存するExcelファイルのパス。
    sheets : dict of {str: polars.DataFrame}
        シート名と書き出すデータフレームの対応。

    Returns
    -------
    None
        値は返さない。指定したパスにブックを保存する。
    """
    workbook = Workbook()
    workbook.remove(workbook.active)
    for sheet_name, frame in sheets.items():
        worksheet = workbook.create_sheet(title=sheet_name)
        worksheet.append(frame.columns)
        for row in frame.iter_rows():
            worksheet.append(list(row))
    workbook.save(path)


def main(show_plots: bool = True) -> None:
    """CCCと収益指標の統計・相関・回帰分析を実行する。

    Parameters
    ----------
    show_plots : bool, default=True
        Trueの場合は分析図を表示する。Falseの場合は保存のみ行う。

    Returns
    -------
    None
        値は返さない。表・図・回帰結果・実行ログを出力する。
    """
    warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")
    logger = configure_logging(project_root)

    with (project_root / "settings" / "config.yaml").open(
        "r", encoding="utf-8"
    ) as file:
        config = yaml.safe_load(file)

    input_path = project_root / config["fp_input"]
    output_dir = project_root / config["output_dir"].lstrip("/\\") / "相関分析"
    output_dir.mkdir(parents=True, exist_ok=True)
    logger.info("相関分析を開始します: 入力=%s", input_path)
    print(f"input_path: {input_path}")
    print(f"output_dir: {output_dir}/")

    df = pl.read_excel(input_path, sheet_id=1, engine="openpyxl").with_columns(
        (pl.col("ROA") * 100).alias("ROA"),
        (pl.col("ROE") * 100).alias("ROE"),
    )
    print("データ件数", df.shape)
    logger.info(
        "データを読み込みました: 行数=%d, 列数=%d, 年度=%s",
        df.height,
        df.width,
        sorted(df.get_column("年度").unique().to_list()),
    )
    display(df.head())

    columns = ["CCC", "ROA", "ROE", "総資産", "売上高"]
    df_stats = describe(df, columns)
    display(df_stats)
    logger.info("全期間の記述統計量:\n%s", df_stats)
    df_stats.write_csv(
        output_dir / config["desc_stats_csv"], include_bom=True, include_header=True
    )

    df_2024 = df.filter(pl.col("年度") == 2024)
    df_stats_2024 = describe(df_2024, columns)
    print("【2024年度のみ】")
    display(df_stats_2024)
    logger.info("2024年度の記述統計量:\n%s", df_stats_2024)
    desc_stats_2024_path = output_dir / config["desc_stats_2024_csv"]
    df_stats_2024.write_csv(
        desc_stats_2024_path, include_bom=True, include_header=True
    )
    print(desc_stats_2024_path)

    corr = df.select(columns).corr()
    display(corr)
    print("\n【CCCとの相関】")
    ccc_corr = corr.select(pl.col("CCC")).to_series()
    print(ccc_corr)
    logger.info(
        "全期間 CCCとの相関係数: %s",
        dict(zip(columns, ccc_corr.to_list())),
    )
    with (output_dir / config["fp_ccc_corr"].lstrip("/\\")).open(
        "w", encoding="utf-8-sig"
    ) as file:
        file.write("CCCとのピアソンの相関係数\n")
        file.write(
            "\n".join(f"{name}    {value}" for name, value in zip(columns, ccc_corr))
        )

    corr_2024 = df_2024.select(columns).corr()
    print("\n【2024年度のみ】")
    display(corr_2024)
    print("\n【2024年度のみ CCCとの相関】")
    ccc_corr_2024 = corr_2024.select(pl.col("CCC")).to_series()
    print(ccc_corr_2024)
    logger.info(
        "2024年度 CCCとの相関係数: %s",
        dict(zip(columns, ccc_corr_2024.to_list())),
    )
    with (output_dir / config["fp_ccc_corr_2024"].lstrip("/\\")).open(
        "w", encoding="utf-8-sig"
    ) as file:
        file.write("2024年度のみ CCCとのピアソンの相関係数\n")
        file.write(
            "\n".join(
                f"{name}    {value}" for name, value in zip(columns, ccc_corr_2024)
            )
        )

    plot_year_scatter(df, "CCC", "ROA", "CCC vs ROA（2020〜2024）")
    plt.savefig(output_dir / config["ccc_roa_png"], dpi=300, bbox_inches="tight")
    logger.info("ROAの年度別散布図を出力しました: %s", output_dir / config["ccc_roa_png"])
    if show_plots:
        plt.show()
    else:
        plt.close()

    plot_year_scatter(df, "CCC", "ROE", "CCC vs ROE（2020〜2024）")
    plt.savefig(output_dir / config["ccc_roe_png"], dpi=300, bbox_inches="tight")
    logger.info("ROEの年度別散布図を出力しました: %s", output_dir / config["ccc_roe_png"])
    if show_plots:
        plt.show()
    else:
        plt.close()

    for column, filename_key in (
        ("ROA", "ccc_roa_2024_png"),
        ("ROE", "ccc_roe_2024_png"),
    ):
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.regplot(
            x=df_2024.get_column("CCC").to_numpy(),
            y=df_2024.get_column(column).to_numpy(),
            scatter_kws={"alpha": 0.7},
            line_kws={"color": "red"},
            ax=ax,
        )
        ax.set_xlabel("CCC（日）")
        ax.set_ylabel(f"{column}（%）")
        ax.set_title(f"CCCと{column}の関係（2024年度）")
        fig.savefig(output_dir / config[filename_key], dpi=300, bbox_inches="tight")
        logger.info(
            "%sの2024年度回帰図を出力しました: %s",
            column,
            output_dir / config[filename_key],
        )
        if show_plots:
            plt.show()
        else:
            plt.close(fig)

    ccc_threshold = df_2024.get_column("CCC").quantile(
        0.99, interpolation="linear"
    )
    outliers = df_2024.filter(pl.col("CCC") > ccc_threshold)
    print("外れ値候補（分位数ベース）:")
    print(outliers.select(["企業名", "年度", "CCC"]))
    logger.info(
        "2024年度 CCCの99パーセンタイル閾値=%s, 外れ値件数=%d",
        ccc_threshold,
        outliers.height,
    )

    df_with = df_2024
    print(f"外れ値ありデータ件数: {df_with.height}")
    df_without = df_2024.filter(pl.col("CCC") <= ccc_threshold)
    print(f"外れ値除去データ件数: {df_without.height}")
    logger.info(
        "2024年度の相関比較: 外れ値あり=%d件, 外れ値除外=%d件",
        df_with.height,
        df_without.height,
    )

    corr_with = df_with.select(columns).corr().with_columns(
        pl.Series("指標", columns)
    )
    corr_without = df_without.select(columns).corr().with_columns(
        pl.Series("指標", columns)
    )
    print("【外れ値を含む相関行列】")
    display(corr_with)
    print("\n【外れ値を除いた相関行列】")
    display(corr_without)
    corr_compare = pl.concat(
        [
            corr_with.with_columns(pl.lit("全体").alias("区分")),
            corr_without.with_columns(pl.lit("外れ値除外").alias("区分")),
        ]
    ).select(["区分", "指標", *columns])
    print("\n【外れ値あり/なし 相関比較】")
    display(corr_compare)
    corr_compare.write_csv(
        output_dir / config["fp_corr_compare_2024"], include_bom=True
    )

    for column, filename_key, ylim, yticks in (
        ("ROA", "fp_ccc_roa_compare_2024", (-25, 30), np.arange(-20, 26, 5)),
        ("ROE", "fp_ccc_roe_compare_2024", (-50, 50), np.arange(-60, 51, 20)),
    ):
        fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
        for ax, frame, title in (
            (axes[0], df_with, "外れ値あり"),
            (axes[1], df_without, "外れ値除外"),
        ):
            sns.regplot(
                x=frame.get_column("CCC").to_numpy(),
                y=frame.get_column(column).to_numpy(),
                scatter_kws={"alpha": 0.7},
                line_kws={"color": "red"},
                ax=ax,
            )
            ax.set_title(f"{column}（2024年度・{title}）")
            ax.set_xlabel("CCC（日）")
            ax.set_ylabel(f"{column}（%）")
            ax.set_ylim(*ylim)
            ax.set_yticks(yticks)
        fig.tight_layout()
        comparison_path = output_dir / config[filename_key]
        fig.savefig(comparison_path, dpi=300, bbox_inches="tight")
        logger.info("%sの外れ値比較図を出力しました: %s", column, comparison_path)
        if show_plots:
            plt.show()
        else:
            plt.close(fig)
    display(df_without)

    excluded_company = "SREホールディングス株式会社"
    df_without_all = df.filter(pl.col("企業名") != excluded_company)
    print("外れ値除外前", df.shape)
    print("外れ値除外後", df_without_all.shape)
    logger.info(
        "回帰分析データ: 除外前=%d件, 除外後=%d件, 除外企業=%s",
        df.height,
        df_without_all.height,
        excluded_company,
    )

    predictors = ["CCC", "総資産", "売上高"]
    x_values = df_without_all.select(predictors).to_numpy()
    y_values = df_without_all.get_column("ROA").to_numpy()
    x_with_constant = sm.add_constant(x_values, has_constant="add")
    model = sm.OLS(y_values, x_with_constant)
    results = model.fit()
    display(results.summary(xname=["const", *predictors]))

    results_cluster = model.fit(
        cov_type="cluster",
        cov_kwds={"groups": df_without_all.get_column("企業名").to_numpy()},
    )
    logger.info(
        "OLS結果: n=%d, R²=%.6f, 調整済みR²=%.6f, 係数=%s, p値=%s",
        int(results.nobs),
        results.rsquared,
        results.rsquared_adj,
        dict(zip(["const", *predictors], results.params.tolist())),
        dict(zip(["const", *predictors], results.pvalues.tolist())),
    )

    print("=" * 80)
    print("通常の標準誤差")
    print("=" * 80)
    display(results.summary(xname=["const", *predictors]))
    print("\n" + "=" * 80)
    print("クラスター標準誤差（企業レベル）")
    print("=" * 80)
    display(results_cluster.summary(xname=["const", *predictors]))

    vif_data = pl.DataFrame(
        {
            "変数": predictors,
            "VIF": [
                variance_inflation_factor(x_with_constant, index + 1)
                for index in range(len(predictors))
            ],
        }
    )
    print("\n" + "=" * 80)
    print("VIF（多重共線性の確認）")
    print("=" * 80)
    print(vif_data)
    logger.info("VIF: %s", vif_data)

    for result, filename_key, title in (
        (results, "ccc_roa_results_txt", "重回帰分析結果"),
        (
            results_cluster,
            "ccc_roa_results_cluster.txt",
            "重回帰分析結果（クラスター標準誤差）",
        ),
    ):
        with (output_dir / config[filename_key]).open(
            "w", encoding="utf-8-sig"
        ) as file:
            file.write(f"{title}\n")
            file.write("=" * 80 + "\n")
            file.write("目的変数: ROA\n")
            file.write("説明変数: CCC, 総資産, 売上高\n")
            file.write(f"サンプル数: {result.nobs}\n")
            file.write("=" * 80 + "\n\n")
            file.write(str(result.summary(xname=["const", *predictors])))

    confidence_intervals = results.conf_int()
    coef_table = pl.DataFrame(
        {
            "変数名": ["定数項", *predictors],
            "係数": results.params,
            "標準誤差（通常）": results.bse,
            "P値（通常）": results.pvalues,
            "標準誤差（クラスター）": results_cluster.bse,
            "P値（クラスター）": results_cluster.pvalues,
            "信頼区間下限(2.5%)": confidence_intervals[:, 0],
            "信頼区間上限(97.5%)": confidence_intervals[:, 1],
        }
    )
    print("回帰係数の詳細情報")
    display(coef_table)

    model_stats = pl.DataFrame(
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
                results.mse_resid**0.5,
                results.nobs,
            ],
        }
    )
    print("モデル全体の統計量")
    display(model_stats)

    save_excel_sheets(
        output_dir / config["ccc_roa_results_xlsx"],
        {"回帰係数": coef_table, "モデル統計量": model_stats, "VIF": vif_data},
    )
    logger.info(
        "回帰分析成果物を出力しました: 記述統計量=%s, 2024年度統計=%s, "
        "相関比較=%s, 回帰結果=%s",
        output_dir / config["desc_stats_csv"],
        desc_stats_2024_path,
        output_dir / config["fp_corr_compare_2024"],
        output_dir / config["ccc_roa_results_xlsx"],
    )
    logger.info("相関分析が完了しました")
    print("\n" + "=" * 80)
    print("ファイル出力完了")
    print("- 回帰分析結果_サマリー.txt")
    print("- 回帰分析結果_係数表.xlsx")
    print("=" * 80)


if __name__ == "__main__":
    main()
