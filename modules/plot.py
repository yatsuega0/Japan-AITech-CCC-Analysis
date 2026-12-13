import matplotlib.pyplot as plt
import numpy as np
import polars as pl
import seaborn as sns
import japanize_matplotlib  # noqa: F401


def plot_industry_box_with_points(df,
                                  cols,
                                  output_dir,
                                  title,
                                  point_size=30,
                                  jitter_width=0.08,
                                  show=True):
    """
    単一カテゴリの箱ひげ図に各企業のデータ点を重ね、中央値・平均値を可視化する関数。

    箱ひげ図の中央値はオレンジ線、平均値は緑色の上向き三角（▲）として表示されます。
    また、各データ点をランダムに横方向へジッター（ばらつき）を加えて重ね描画し、
    データの分布を直感的に把握できるようにします。
    生成したグラフは画面に表示されると同時に、カレントディレクトリ直下に PNG 形式で保存されます。

    Parameters
    ----------
    df : polars.DataFrame
        描画対象となるデータフレーム。
        `cols` で指定された列名のデータを使用します。

    cols : str
        箱ひげ図に使用する数値列名。

    title : str
        グラフタイトルおよび出力ファイル名のベースとなる文字列。
        出力ファイル名は `"./{title}_企業別{cols}分布.png"` となります。

    point_size : int, optional, default=30
        各データ点（企業データ）を散布図として描画する際のマーカーサイズ。

    jitter_width : float, optional, default=0.08
        各データ点の横方向ジッター（ばらつき）の幅。
        値を大きくするとデータ点が水平方向により広がります。

    show : bool, optional, default=True
        True の場合は図を表示し、False の場合は表示せずに閉じます。

    Returns
    -------
    None
        グラフを表示し、PNGファイルを保存します。戻り値はありません。

    Notes
    -----
    - 出力ファイルはカレントディレクトリ (`./`) に保存されます。
    - ファイル名は `"{title}_企業別{cols}分布.png"` です。
    - 平均値（mean）は緑色の上向き三角、中央値（median）はオレンジの横線で表示されます。

    Examples
    --------
    >>> import polars as pl
    >>> data = pl.DataFrame({'ROE': [5.2, 7.1, 4.8, 9.3, 6.5]})
    >>> plot_industry_box_with_points(data, cols='ROE', title='製造業')
    画像を保存しました: ./製造業_企業別ROE分布.png
    （グラフが表示されます）
    """
    values = df.get_column(cols).to_numpy()

    fig, ax = plt.subplots(figsize=(6, 5))

    # 箱ひげ図（中央値=オレンジ線、平均=緑三角）
    box = ax.boxplot(
        values,
        positions=[0],
        widths=0.15,
        showmeans=True,
        showfliers=False,
        meanprops=dict(marker="^", markersize=6, color="green")
    )

    # 凡例
    median_line = plt.Line2D([0], [0],
                             color='orange',
                             lw=2,
                             label='中央値（Median）')
    mean_marker = plt.Line2D([0], [0],
                             marker='^',
                             color='w',
                             markerfacecolor='green',
                             markersize=8,
                             label='平均値（Mean）')
    ax.legend(handles=[median_line, mean_marker], loc='upper left', fontsize=9)

    # 各企業の点（横方向にジッターを加える）
    rng = np.random.default_rng(42)
    x_points = (rng.random(len(df)) - 0.5) * jitter_width
    y_points = values
    ax.scatter(x_points, y_points, s=point_size, color="black", zorder=3)

    # 中央値と平均値を計算
    median_val = np.median(y_points)
    mean_val = np.mean(y_points)

    # 数値ラベルを表示（箱の右側あたりに配置）
    ax.text(-0.18, median_val, f"中央値: {median_val:.1f}", color="orange",
            fontsize=9, va="center", ha="right")
    ax.text(0.18, mean_val, f"平均値: {mean_val:.1f}", color="green",
            fontsize=9, va="center", ha="left")

    # 軸設定
    ax.set_xlim(-0.35, 0.5)
    ax.set_xticks([0])
    ax.set_xticklabels([title])
    ax.set_ylabel(cols)
    # ax.set_title(f"{title}_企業別{cols}分布")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    # PNGファイルとして保存
    filename = f"{output_dir}/{title}_企業別{cols}分布.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"画像を保存しました: {filename}")

    if show:
        plt.show()
    else:
        plt.close(fig)


def scatter_with_year_color(
    df: pl.DataFrame,
    x_col: str,
    y_col: str,
    title: str | None = None,
    figsize: tuple[float, float] = (6, 4),
    alpha: float = 0.7,
    palette_name: str = "tab10"
) -> None:
    """
    年度ごとに色分けした散布図と、全サンプルを対象とした回帰直線（regplot）を
    1枚の図として描画するユーティリティ関数。

    主な用途
    --------
    ・CCC と ROA / ROE / 規模指標の関係を、年度ごとの分布と
      「5年分まとめた線形トレンド（回帰線）」の両方で可視化したい場合。
    ・年度ダミーを入れた回帰をやらずに、ざっくりと「全期間の傾き」と
      「年度ごとのばらつき」を一枚で確認したい場合。

    前提条件
    --------
    ・`df` に次の列が存在していること:
        - "年度" : int または str（色分けのカテゴリ軸）
        - `x_col` : 数値（横軸）
        - `y_col` : 数値（縦軸）
    ・`x_col`, `y_col` は欠損がある場合、事前に除去・補完しておくことが望ましい。

    パラメータ
    ----------
    df : polars.DataFrame
        プロット対象のデータフレーム。
        少なくとも "年度", `x_col`, `y_col` の3列を含むこと。
    x_col : str
        横軸に使用する列名（例: "CCC"）。
    y_col : str
        縦軸に使用する列名（例: "ROA", "ROE", "総資産", "売上高" 等）。
    title : str, optional
        図のタイトル。None の場合は自動で `"{x_col} vs {y_col}"` を設定。
    figsize : tuple of float, default (6, 4)
        matplotlib の `plt.figure(figsize=...)` に渡す図のサイズ。
    alpha : float, default 0.7
        散布図の点の透明度。0〜1 の範囲で指定。
    palette_name : str, default "tab10"
        年度ごとの色分けに使うカラーパレット名。
        seaborn の `color_palette` に渡される。

    動作仕様
    --------
    1. `年度` のユニーク値ごとにループし、年度ごとに異なる色で散布図を描画する。
    2. その上から、`sns.regplot` を `scatter=False` で呼び出し、
       全サンプル（全年度）を対象とする単回帰直線のみを黒色で描画する。
    3. 凡例ラベルには年度を用い、legend のタイトルは "年度" とする。
    4. x軸・y軸ラベルには `x_col`, `y_col` をそのまま用いる。
    5. `plt.show()` まで実行するため、戻り値は None（図を描くだけ）。

    戻り値
    ------
    None
        図の描画のみを行い、値は返さない。

    注意点
    ------
    ・年度ごとの傾き（年度別に回帰直線を引く）を見たい場合は、
      本関数ではなく、年度ごとに `sns.regplot` を個別に呼び出す必要がある。
    ・外れ値の影響が大きい場合、回帰直線の傾きが歪むため、
      外れ値除外版のデータフレームを別途作成し、本関数に渡すことを推奨。
    """
    # 図の準備
    plt.figure(figsize=figsize)

    # 年度ごとに色を設定
    years = sorted(df.get_column("年度").unique().to_list())
    palette = sns.color_palette(palette_name, len(years))

    # 年度別に散布図
    for i, y in enumerate(years):
        tmp = df.filter(pl.col("年度") == y)
        plt.scatter(
            tmp.get_column(x_col).to_numpy(),
            tmp.get_column(y_col).to_numpy(),
            color=palette[i],
            alpha=alpha,
            label=str(y)
        )

    # 全サンプルに対する回帰直線（regplot）
    sns.regplot(
        x=df.get_column(x_col).to_numpy(),
        y=df.get_column(y_col).to_numpy(),
        scatter=False,
        color="black",
        line_kws={"linewidth": 2}
    )

    # ラベル・タイトルなど
    if title is None:
        title = f"{x_col} vs {y_col}"
    plt.title(title)
    plt.xlabel(x_col)
    plt.ylabel(y_col)
    plt.legend(title="年度")
    plt.grid(True)
    plt.tight_layout()
