"""Главное окно приложения «Дневник тренировок»."""

from __future__ import annotations

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMainWindow, QMessageBox, QTabWidget

from src.domain.models import GOAL_LABELS_RU
from src.storage.repository import WorkoutRepository
from .analytics_tab import AnalyticsTab
from .exercises_tab import ExercisesTab
from .goals_tab import GoalsTab
from .journal_tab import JournalTab


class MainWindow(QMainWindow):
    """Корневое окно, объединяющее журнал, справочник, цели и графики."""

    def __init__(self, repo: WorkoutRepository) -> None:
        super().__init__()
        self._repo = repo
        self.setWindowTitle("Дневник тренировок — Учёт тренировок и упражнений")
        self.resize(1120, 740)

        self._tabs = QTabWidget()
        self._journal_tab = JournalTab(self._repo)
        self._exercises_tab = ExercisesTab(self._repo)
        self._goals_tab = GoalsTab(self._repo)
        self._analytics_tab = AnalyticsTab(self._repo)

        self._tabs.addTab(self._journal_tab, "Журнал и тренировка")
        self._tabs.addTab(self._exercises_tab, "Справочник упражнений")
        self._tabs.addTab(self._goals_tab, "Цели и норма")
        self._tabs.addTab(self._analytics_tab, "Аналитика и графики")
        self.setCentralWidget(self._tabs)

        self._journal_tab.workouts_changed.connect(self._on_data_updated)
        self._exercises_tab.exercises_changed.connect(self._on_data_updated)
        self._goals_tab.profile_saved.connect(self._update_status_bar)

        self._init_menu()
        self._update_status_bar()

    def _init_menu(self) -> None:
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("Файл")

        demo_action = QAction("Загрузить демо-тренировки (14 дней)", self)
        demo_action.triggered.connect(self._load_demo_from_menu)
        file_menu.addAction(demo_action)

        exit_action = QAction("Выход", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        help_menu = menu_bar.addMenu("Справка")
        about_action = QAction("О программе", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _load_demo_from_menu(self) -> None:
        self._repo.seed_demo_workouts()
        self._journal_tab.refresh()
        self._on_data_updated()
        QMessageBox.information(
            self,
            "Демо-данные загружены",
            "Добавлено 7 демонстрационных тренировок за последние 14 дней.",
        )

    def _on_data_updated(self) -> None:
        self._goals_tab.refresh_progress_only()
        self._analytics_tab.refresh()
        self._update_status_bar()

    def _update_status_bar(self) -> None:
        ex_count = len(self._repo.list_exercises())
        w_count = len(self._repo.list_workouts())
        profile = self._repo.get_profile()
        self.statusBar().showMessage(
            f"Справочник: {ex_count} упр.  |  Тренировок в журнале: {w_count}  |  "
            f"Цель: {GOAL_LABELS_RU[profile.goal]}  |  БД: {self._repo.db_path}"
        )

    def _show_about(self) -> None:
        QMessageBox.about(
            self,
            "О программе",
            "Дневник тренировок (Команда 5)\n"
            "Учёт упражнений, тренировок с подходами, расхода калорий, "
            "норм под цель и графиков нагрузки.",
        )
