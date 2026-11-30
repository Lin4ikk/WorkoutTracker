"""Точка сборки и запуска GUI-приложения."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Sequence

from PySide6.QtWidgets import QApplication

from src.storage.database import get_default_db_path
from src.storage.repository import WorkoutRepository
from src.ui.main_window import MainWindow
from src.ui.styles import APP_STYLESHEET


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки (`--db`, `--seed`)."""
    parser = argparse.ArgumentParser(description="Дневник тренировок — учёт тренировок и упражнений")
    parser.add_argument(
        "--db",
        type=Path,
        default=None,
        help="Путь к файлу SQLite (по умолчанию data/workouts.db)",
    )
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Предзагрузить демонстрационные тренировки за 14 дней при старте",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def main(argv: Sequence[str] | None = None) -> int:
    """Инициализирует репозиторий, применяет тему и открывает главное окно."""
    args = parse_args(argv)
    db_path = args.db if args.db is not None else get_default_db_path()
    repo = WorkoutRepository(db_path)

    if args.seed and not repo.list_workouts():
        repo.seed_demo_workouts()

    app = QApplication.instance() or QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLESHEET)

    window = MainWindow(repo)
    window.show()
    return app.exec()
