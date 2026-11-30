"""Главное окно приложения «Дневник тренировок»."""

from __future__ import annotations

from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from src.domain.models import GOAL_LABELS_RU
from src.storage.repository import WorkoutRepository
from .analytics_tab import AnalyticsTab
from .exercises_tab import ExercisesTab
from .goals_tab import GoalsTab
from .journal_tab import JournalTab


class MainWindow(QMainWindow):
    """Корневое окно, объединяющее шапку, журнал, справочник, цели и графики."""

    def __init__(self, repo: WorkoutRepository) -> None:
        super().__init__()
        self._repo = repo
        self.setWindowTitle("Дневник тренировок — Учёт тренировок и упражнений")
        self.resize(1180, 780)

        central = QWidget()
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(14, 12, 14, 10)
        root_layout.setSpacing(10)

        # Верхняя шапка приложения
        header = QFrame()
        header.setObjectName("HeaderBar")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(18, 12, 18, 12)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_lbl = QLabel("Дневник тренировок")
        title_lbl.setObjectName("HeaderTitle")
        subtitle_lbl = QLabel("Справочник упражнений • Подходы и калории • Нормы под цель • Аналитика")
        subtitle_lbl.setObjectName("HeaderSubtitle")
        title_col.addWidget(title_lbl)
        title_col.addWidget(subtitle_lbl)

        self._goal_badge = QLabel()
        self._goal_badge.setObjectName("GoalBadge")

        header_layout.addLayout(title_col)
        header_layout.addStretch()
        header_layout.addWidget(self._goal_badge)

        self._tabs = QTabWidget()
        self._journal_tab = JournalTab(self._repo)
        self._exercises_tab = ExercisesTab(self._repo)
        self._goals_tab = GoalsTab(self._repo)
        self._analytics_tab = AnalyticsTab(self._repo)

        self._tabs.addTab(self._journal_tab, "Журнал и тренировка")
        self._tabs.addTab(self._exercises_tab, "Справочник упражнений")
        self._tabs.addTab(self._goals_tab, "Цели и норма")
        self._tabs.addTab(self._analytics_tab, "Аналитика и графики")

        root_layout.addWidget(header)
        root_layout.addWidget(self._tabs, stretch=1)
        self.setCentralWidget(central)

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
        goal_text = GOAL_LABELS_RU[profile.goal]
        self._goal_badge.setText(f"Цель: {goal_text}")
        self.statusBar().showMessage(
            f"Справочник: {ex_count} упр.  •  Тренировок в журнале: {w_count}  •  "
            f"Цель: {goal_text}  •  БД: {self._repo.db_path}"
        )

    def _show_about(self) -> None:
        QMessageBox.about(
            self,
            "О программе",
            "Дневник тренировок (Команда 5)\n"
            "Учёт упражнений, тренировок с подходами, расхода калорий, "
            "норм под цель и графиков нагрузки.",
        )
