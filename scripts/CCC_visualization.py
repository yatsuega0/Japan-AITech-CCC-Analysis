"""
日本AI企業のキャッシュ・コンバージョン・サイクル（CCC）に関する可視化スクリプト
"""

import sys
import warnings
from pathlib import Path

import japanize_matplotlib  # noqa: F401
import matplotlib.pyplot as plt
import numpy as np
import polars as pl
import yaml
from scipy.stats import gaussian_kde

project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from modules.logging_config import configure_logging
from modules.plot import plot_industry_box_with_points


def main(show_plots: bool = True) -> None:
    """設定に従ってCCC構成要素の分布図とCCCヒストグラムを作成する。

    Parameters
    ----------
    show_plots : bool, default=True
        Trueの場合は作成した図を表示する。Falseの場合は保存のみ行う。

    Returns
    -------
    None
        値は返さない。画像と実行ログを出力する。
    """
    warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")
    logger = configure_logging(project_root)

    config_path = project_root / "settings" / "config.yaml"
    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    input_path = project_root / config["input_data"]
    output_dir = project_root / config["output_dir"].lstrip("/")
    output_dir.mkdir(parents=True, exist_ok=True)

    logger.info(
        "可視化を開始します: 入力=%s, シート=%s",
        input_path,
        config["sheet_name"],
    )
    print(input_path)
    print(f"output_path: {output_dir}/")

    df = pl.read_excel(
        input_path,
        sheet_name=config["sheet_name"],
        columns=config["use_cols"],
        engine="openpyxl",
    )
    print(df.shape)
    logger.info("データを読み込みました: 行数=%d, 列数=%d", df.height, df.width)
    ccc_summary = df.select(
        pl.col("CCC").min().alias("min"),
        pl.col("CCC").mean().alias("mean"),
        pl.col("CCC").max().alias("max"),
    ).row(0, named=True)
    logger.info("CCCの概要統計量: %s", ccc_summary)

    rename_cols = {
        "売上債権回転期間": "RCP",
        "棚卸資産回転期間": "ICP",
        "支払債務回転期間": "PDP",
    }
    df = df.rename(rename_cols)

    for column in ("CCC", "RCP", "ICP", "PDP"):
        plot_industry_box_with_points(
            df,
            cols=column,
            output_dir=str(output_dir),
            title="日本AI企業",
            show=show_plots,
        )
        logger.info(
            "分布図を出力しました: %s",
            output_dir / f"日本AI企業_企業別{column}分布.png",
        )

    plt.close("all")
    fig, ax = plt.subplots()
    ccc = df.get_column("CCC").to_numpy()
    _, bin_edges, _ = ax.hist(
        ccc,
        bins=8,
        color="skyblue",
        edgecolor="black",
        alpha=0.5,
    )

    kde = gaussian_kde(ccc)
    x = np.linspace(ccc.min(), ccc.max(), 300)
    bin_width = bin_edges[1] - bin_edges[0]
    y = kde(x) * len(ccc) * bin_width

    ax.plot(x, y, color="orange", linewidth=2)
    ax.set_xlabel("キャッシュ・コンバージョン・サイクル（CCC）")
    ax.set_ylabel("企業数（頻度）")
    ax.grid(axis="y", linestyle="--", alpha=0.6)
    fig.tight_layout()
    output_path = output_dir / "CCC_分布ヒストグラム.png"
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    logger.info(
        "CCCヒストグラムを出力しました: %s (対象件数=%d)",
        output_path,
        len(ccc),
    )
    print(f"画像を保存しました: {output_path}")
    if show_plots:
        plt.show(block=True)
    else:
        plt.close(fig)


if __name__ == "__main__":
    main()

# %%
