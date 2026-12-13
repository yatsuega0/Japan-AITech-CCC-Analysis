---
name: Python_Instructions
description: "Instructions for Python files"
applyTo: "**/*.py" # プロジェクト内にある Python ファイルすべてに適用（"*.py"だとプロジェクト直下のファイルにしか適用されない）
---

# Python Coding Rules
## General
  - Follow PEP 8.
  - Use Polars as the default DataFrame library.
  - Use type hints only for function and method signatures (arguments and return values) and module-level constants.
  - Do not use type annotations for local variables inside functions (for example, `x: int = 1`). If the type is not obvious, add a comment.
  - Use snake_case for variable names.
  - Write NumPy-style docstrings for functions and classes.
  - Avoid code with side effects or non-referentially transparent behavior whenever possible.
  - If side effects are unavoidable, clearly state that in comments.
  - For custom functions, do not omit optional arguments. If defaults exist, always pass them explicitly.

## Comments
- Add comments to explain intent or logic where needed.
- Add detailed comments for complex logic.
- Add `TODO` comments for unimplemented features or areas needing improvement.
- Use `FIXME` comments to highlight known issues and required fixes.
- Use `HACK` comments for temporary workarounds that are not ideal.
- Use `NOTE` comments for important cautions or intent.

## Filtering
- Before and after filtering, explicitly show row counts (and column counts when relevant) using `len(df)` or `DataFrame.shape`.
- For complex filter conditions, prioritize readability so third parties can understand them.
- If filter conditions include magic numbers, document their meaning in comments.
- Do not hardcode condition values (for example, score thresholds or age ranges). Put them in configuration files such as `config.yaml` or `config.py` and reference variables in code.
- Centralize such variables in one place and clearly identify that file (for example, `config.py`).

## Data Join Processing
- Confirm that join key data types match on both tables before joining.
  - Explicitly convert join key types using `pl.col(...).cast(...)` or equivalent.
  - Joining with mismatched types can cause unintended missing values or missed joins.
- If join keys are character columns representing numeric identifiers, consider normalizing digit length.
  - Example: if `0123` and `123` refer to the same ID, zero-padding helps prevent missed joins.
  - Use methods such as `str.zfill()` or `str.pad()`.
- Prefer one-to-one joins by default.
  - If join keys are not unique, validate key uniqueness before joining because row inflation or missing data may occur.
  - Use `DataFrame.join(..., validate="1:1" | "1:m" | "m:1")` when possible.
  - If one-to-many or many-to-many joins are unavoidable, document the reason and expected impact.
- For one-to-many joins, explicitly note this in comments.
  - Example: `# This is a one-to-many join; row counts are expected to increase after the join.`
  - Always quantify and validate row count changes before and after joining.
  - Confirm that the base table has unique join keys.
- Many-to-many joins are discouraged by default.
  - If required, document the reason and expected outcome with extra care.
  - Example: `# This is a many-to-many join; row counts may increase significantly after the join.`
  - Always quantify and validate row count changes before and after joining.
  - Confirm in advance that the join is intentional (for example, by checking key distributions and row count deltas).

## Missing Value Handling
- Explicitly define what counts as missing.
  - Include not only `NaN`, `None`, and `NaT`, but also special code values (for example, `-9999`, `"unknown"`).
  - Example:
  ```python
  import polars as pl
  import numpy as np
  # Sample data
  df = pl.DataFrame({
      "age": [25, np.nan, 30, -9999, 22],
      "gender": ["M", "?", "F", "F", None],
      "cust_id": ["001", "002", "003", "004", "005"],
  })

  # Missing value definition
  # Treat -9999 and "?" as missing in addition to NaN/None/NaT.
  missing_values = [np.nan, None, -9999, "?"]

  # Normalize missing representations to null.
  df = df.with_columns(
      [
          pl.when(pl.col("age").is_in([-9999]) | pl.col("age").is_nan())
          .then(None)
          .otherwise(pl.col("age"))
          .alias("age"),
          pl.when(pl.col("gender").is_in(["?"]))
          .then(None)
          .otherwise(pl.col("gender"))
          .alias("gender"),
      ]
  )
  print(df)
  print("Null counts:\n", df.null_count())
  ```
- Check record count differences before and after processing.
  - Compare counts and log differences when needed.
  - If the difference is non-zero, treat it as a review target and document why.
  - Example:
  ```python
  print(df.shape)
  # Drop rows containing null values.
  df_cleaned = df.drop_nulls()
  print(df_cleaned.shape)
  removed_count = df.height - df_cleaned.height
  print(f"Removed records: {removed_count}")
  ```
- Keep rationale for missing-value handling in code comments or separate files (such as `.md` or `.txt`) and keep them synchronized with code.
- Use Polars methods such as `null_count()`, `drop_nulls()`, `fill_null()`, and `fill_nan()` rather than custom implementations.

## File Path Handling
- Use the standard library `pathlib` for path operations.
  - Example:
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
      # Read input.
      import polars as pl
      df = pl.read_csv(input_file)
      # Save processed output.
      df.write_parquet(output_file)

  # 絶対パスの取得
  abs_path = input_file.resolve()
  print(f"Absolute path: {abs_path}")
  ```
- Applicability:
  - Apply to all Python code that handles file paths.
  - Apply when OS-independent behavior is required.
  - Apply in data mart (data source) implementations that perform file I/O or directory operations.
  - Apply in cross-platform development including Linux environments (for example, AWS or GCP) and Windows.

- Anti-patterns (avoid):
  - Path creation using `os.path` string joining (for example, `os.path.join("dir", "file.csv")`).
  - Direct string concatenation for paths (for example, `"dir/" + "file.csv"`).
  - Hardcoding OS-specific separators in code.
  - Fixed relative paths that cause environment-dependent behavior.

## Prohibited
- Pandas-specific inspection methods are prohibited in this project.
- For data overview in Polars, use `df.schema`, `df.dtypes`, `df.shape`, and `df.null_count()` separately.
