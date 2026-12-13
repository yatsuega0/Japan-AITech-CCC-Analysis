"""可視化と相関分析を順番に実行するエントリーポイント."""

from pathlib import Path

from modules.logging_config import configure_logging
from scripts.CCC_correlation_analysis import main as run_correlation_analysis
from scripts.CCC_visualization import main as run_visualization


def main() -> None:
    """可視化と相関分析を順に実行し、処理状況をログに記録する。

    Returns
    -------
    None
        値は返さない。各分析で発生した例外はログに記録した後、再送出する。
    """
    project_root = Path(__file__).resolve().parent
    logger = configure_logging(project_root)
    logger.info("分析処理を開始します")

    for analysis_name, analysis in (
        ("可視化", run_visualization),
        ("相関分析", run_correlation_analysis),
    ):
        logger.info("%sを開始します", analysis_name)
        try:
            analysis(show_plots=False)
        except Exception:
            logger.exception("%sでエラーが発生しました", analysis_name)
            raise
        logger.info("%sが完了しました", analysis_name)

    logger.info("すべての分析処理が完了しました")


if __name__ == "__main__":
    main()
