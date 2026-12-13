# Copilot への指示

## プロジェクト概要

このリポジトリでは、日本のAI企業のキャッシュ・コンバージョン・サイクル（CCC）と財務指標を分析します。`input/` 内のExcelブックが元データで、`settings/config.yaml` にブックのパス、シート名、出力ファイル名を定義し、分析結果を `output/` に、実行ログを `logs/analysis.log` に出力します。`logs/` と分析生成物はGit管理対象外です。

スクリプトとノートブックでは、関連する別々の分析を行います。

- `main.py` は可視化と相関分析を順に実行します。各スクリプトは単体でも実行できます。
- `scripts/CCC_correlation_analysis.py` はPolarsで記述統計量とピアソン相関を算出し、CCCの高い外れ値を含む場合と除外した場合の2024年度の結果を比較して、回帰分析を行います。
- `scripts/CCC_year_over_year_regression.py` と `scripts/CCC_correlation_analysis.ipynb` は企業ごとの前年比差分をPolarsで算出し、StatsmodelsでROAの重回帰分析を行います。
- `scripts/CCC_clustering.py` は回転期間とCCCの特徴量を標準化し、K-meansでクラスタリングした後、PCAで可視化します。
- `scripts/CCC_visualization.py` は `CCC_可視化.ipynb` の可視化をPolarsで実行するスクリプトです。ノートブックも探索・可視化の作業ファイルとして残しています。`modules/plot.py` には再利用する描画関数があります。
- `scripts/*.ipynb` にはその他の探索的分析・可視化のワークフローがあります。

## 環境とコマンド

- `pyproject.toml` と `uv.lock` に定義された依存関係は `uv sync` でインストールします。
- Pythonの実行・検証には、このリポジトリの仮想環境を使うため、`uv run python ...` を使用します。
- すべての分析を実行する場合は `uv run python main.py` を使用します。作業ディレクトリがリポジトリ外の場合は `uv run --project <リポジトリのパス> python <リポジトリのパス>/main.py` とします。
- 現在、自動テスト、個別テストの実行方法、ビルドコマンド、リンター設定は定義されていません。
- Pythonスクリプトは `__file__` を基準にプロジェクトルートを求めるため、任意の作業ディレクトリから実行できます。入力パスはプロジェクトルートからの相対パスとして設定します。

## リポジトリ固有の規約

- ブックの場所、使用するシート、生成するファイル名は分析コードに直書きせず、`settings/config.yaml` で管理します。
- 日本語の列名や出力ラベルを使用しています。データ変換時もこれらの名前を維持し、プロットでは `japanize-matplotlib` を引き続き利用します。
- CSVは表計算ソフトで日本語を正しく扱えるよう、`encoding="utf-8-sig"` で出力します。
- スクリプトと再利用する描画関数のDataFrame操作にはPolarsを使用します。NumPyやStatsmodelsなどのライブラリ境界では必要に応じて配列へ変換します。
- ノートブックもスクリプトと並ぶ分析成果物です。どちらかの処理を変更する際は、共通する計算や描画の挙動を揃えてください。
