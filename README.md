# Japan-AITech-CCC-Analysis

## プロジェクト概要

卒業論文の分析に使用するソースコードです。日本のAI企業を対象に、キャッシュ・コンバージョン・サイクル（CCC）と収益指標の関連性を分析します。分析にはPolarsを使用し、可視化、相関分析、回帰分析などを行います。

## プロジェクト構成

```text
.
├── input/                         # 分析に使用する入力データ
├── modules/                       # 可視化・ログ出力の共通処理
├── output/                        # 分析結果・図の出力先
├── scripts/
│   ├── CCC_clustering.py          # CCCに関するクラスタリング
│   ├── CCC_correlation_analysis.py # CCCと収益指標の相関分析
│   ├── CCC_visualization.py       # CCCおよび構成要素の可視化
│   └── CCC_year_over_year_regression.py # 年次変化を用いた回帰分析
├── settings/
│   └── config.yaml                # 入力データや分析・出力設定
├── main.py                        # 可視化と相関分析の一括実行
├── README.md                      # プロジェクト概要と実行手順
├── pyproject.toml                 # Pythonプロジェクト・依存関係の設定
└── uv.lock                        # 依存関係のロックファイル
```

## 技術スタック

- Python 3.15.2以上
- uv（環境・依存関係の管理）
- Polars（表データ処理）
- Matplotlib、Seaborn、japanize-matplotlib（可視化）
- NumPy、SciPy、scikit-learn、statsmodels（数値計算・統計分析・機械学習）
- PyYAML（設定ファイルの読み込み）
- openpyxl（Excelファイルの読み込み）

## 手元での実行手順

1. Python 3.15.2以上と[uv](https://docs.astral.sh/uv/getting-started/installation/)をインストールします。
2. リポジトリのルートディレクトリで、依存関係をインストールします。

   ```bash
   uv sync
   ```

3. [分析用入力データ v1 のRelease](https://github.com/yatsuega0/Japan-AITech-CCC-Analysis/releases/tag/input-data-v1)から `input-data-v1.zip` をダウンロードし、リポジトリのルートディレクトリで展開します。

   ```bash
   unzip input-data-v1.zip -d input/
   ```

   ZIPには3つのExcelファイルが含まれていますが、現在のコードで参照するのは `settings/config.yaml` で指定されている `CCC_集計結果.xlsx` と `CCCと収益性.xlsx` です。`CCC_summary.xlsx` は現在のコードでは使用していません。シート名や列名は同設定および分析コードが想定する形式に合わせてください。
4. ルートディレクトリから一括実行します。

   ```bash
   uv run python main.py
   ```

`main.py` は可視化と相関分析を実行します。結果は `output/` 以下に、実行ログは `logs/analysis.log` に出力されます。クラスタリングと年次変化の回帰分析は、それぞれ `scripts/CCC_clustering.py`、`scripts/CCC_year_over_year_regression.py` から実行できます。

## 論文で使用している可視化

論文では、本プロジェクトの分析に加え、以下のTableau Publicで作成した可視化も使用しています。

- [日本AI企業CCC平均値_時系列推移](https://public.tableau.com/app/profile/ryou.ohyatsu/viz/AICCC_/AICCC_)
- [業界別_CCC平均値](https://public.tableau.com/app/profile/ryou.ohyatsu/viz/_CCC_17636060510860/_CCC)
