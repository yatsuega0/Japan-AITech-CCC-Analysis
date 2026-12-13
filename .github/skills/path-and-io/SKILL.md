---
name: path-and-io
description: Use this when reading from or writing to local files — including constructing file paths with pathlib, creating directories, choosing output locations, and using path utilities from src/analysis_project/paths.py.
---

# Skill: Path and I/O

Use this skill when reading from or writing to local files.

## Rules

- Use `pathlib.Path` for all file path operations.
- **Do not** hard-code absolute local paths.
- Prefer paths relative to repository root or configured directories.
- Use the path utilities in `src/analysis_project/paths.py`.
- **Do not** write outputs into raw data directories (`data/raw/`, `data/external/`).
- Create parent directories explicitly when writing outputs: `path.parent.mkdir(parents=True, exist_ok=True)`.
- Use descriptive file names.
- Include dates or run identifiers when outputs are time-dependent.
- Avoid overwriting existing outputs unless explicitly requested.

## Example

```python
from analysis_project.paths import outputs_dir, ensure_parent_dir

# 出力パスを構成
output_path = outputs_dir() / "tables" / "summary_2024q1.csv"

# 親ディレクトリを作成してから書き込み
ensure_parent_dir(output_path)
df.write_csv(output_path)
```

```python
from pathlib import Path

# データディレクトリの定義
data_dir = Path('/opt/ml/processing/input')

# ファイルパスの生成(os非依存)
input_file = data_dir / 'customer.csv'
output_dir = Path("/opt/ml/processing/output")
output_file = output_dir / 'result.parquet'

# ディレクトリの作成（存在しない場合）
output_dir.mkdir(parents=True, exist_ok=True)

# ファイルの存在確認
if input_file.exists():
    # ファイルの読み込み
    import pandas as pd
    df = pd.read_csv(input_file)
    # 処理後の保存
    df.to_parquet(output_file, index=False)

# 絶対パスの取得
abs_path = input_file.resolve()
print(f"絶対パス: {abs_path}")
```