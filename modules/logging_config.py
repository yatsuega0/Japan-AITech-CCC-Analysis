import logging
from pathlib import Path


def configure_logging(project_root: Path) -> logging.Logger:
    """ファイルとコンソールに出力するロガーを設定する。

    Parameters
    ----------
    project_root : pathlib.Path
        `logs/analysis.log`を作成するプロジェクトルート。

    Returns
    -------
    logging.Logger
        `ccc`名前空間のロガー。
    """
    log_dir = project_root / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "analysis.log"

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    if not any(
        isinstance(handler, logging.FileHandler)
        and Path(handler.baseFilename) == log_path.resolve()
        for handler in root_logger.handlers
    ):
        formatter = logging.Formatter(
            "%(asctime)s %(levelname)s %(name)s: %(message)s"
        )
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)

    if not any(
        isinstance(handler, logging.StreamHandler)
        and not isinstance(handler, logging.FileHandler)
        for handler in root_logger.handlers
    ):
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(
            logging.Formatter("%(levelname)s %(name)s: %(message)s")
        )
        root_logger.addHandler(console_handler)

    logger = logging.getLogger("ccc")
    logger.info("ログ出力先: %s", log_path)
    return logger
