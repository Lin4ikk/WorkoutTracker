"""Главное окно приложения «Дневник тренировок» с лёгкой верхней навигацией."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.domain.models import GOAL_LABELS_RU
from src.storage.repository import WorkoutRepository
from .analytics_tab import AnalyticsTab
from .exercises_tab import ExercisesTab
from .goals_tab import GoalsTab
from .icons import make_nav_icon
from .journal_tab import JournalTab


class MainWindow(QMainWindow):
    """Корневое окно: компактная верхняя панель вкладок и просторная рабочая область."""

    def __init__(self, repo: WorkoutRepository) -> None:
        super().__init__()
        self._repo = repo
        self.setWindowTitle("Дневник тренировок — Учёт тренировок и упражнений")
        self.resize(1240, 810)

        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ---------- Верхняя панель навигации ----------
        top_bar = QFrame()
        top_bar.setObjectName("TopNavBar")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(20, 10, 20, 10)
        top_layout.setSpacing(16)

        # Бренд слева
        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)
        logo = QLabel()
        logo.setFixedSize(36, 36)
        logo.setStyleSheet("background-color: #2563EB; border-radius: 9px;")
        logo.setPixmap(make_nav_icon("exercises", color="#FFFFFF", size=20).pixmap(20, 20))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        brand_text = QVBoxLayout()
        brand_text.setSpacing(0)
        brand_title = QLabel("Дневник тренировок")
        brand_title.setObjectName("BrandTitle")
        brand_sub = QLabel("Календарь • Подходы • Нормы • Графики")
        brand_sub.setObjectName("BrandSub")
        brand_text.addWidget(brand_title)
        brand_text.addWidget(brand_sub)

        brand_row.addWidget(logo)
        brand_row.addLayout(brand_text)

        # Навигационные пилюли по центру
        nav_box = QFrame()
        nav_box.setObjectName("NavPillBox")
        nav_layout = QHBoxLayout(nav_box)
        nav_layout.setContentsMargins(4, 4, 4, 4)
        nav_layout.setSpacing(4)

        self._journal_tab = JournalTab(self._repo)
        self._exercises_tab = ExercisesTab(self._repo)
        self._goals_tab = GoalsTab(self._repo)
        self._analytics_tab = AnalyticsTab(self._repo)

        self._stack = QStackedWidget()
        self._stack.addWidget(self._journal_tab)
        self._stack.addWidget(self._exercises_tab)
        self._stack.addWidget(self._goals_tab)
        self._stack.addWidget(self._analytics_tab)

        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)
        self._nav_buttons: list[tuple[QPushButton, str]] = []

        nav_items = [
            ("Календарь и журнал", "calendar"),
            ("Упражнения", "exercises"),
            ("Моя цель", "goals"),
            ("Графики", "analytics"),
        ]
        for idx, (label, icon_kind) in enumerate(nav_items):
            btn = QPushButton(f" {label}")
            btn.setObjectName("TopNavBtn")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setIconSize(QSize(16, 16))
            btn.clicked.connect(lambda _c=False, i=idx: self.switch_page(i))
            self._nav_group.addButton(btn, idx)
            self._nav_buttons.append((btn, icon_kind))
            nav_layout.addWidget(btn)

        # Бейдж цели + быстрая кнопка добавления тренировки справа
        self._goal_badge = QLabel()
        self._goal_badge.setObjectName("GoalHeaderBadge")

        quick_add_btn = QPushButton("+ Тренировка")
        quick_add_btn.setObjectName("PrimaryButton")
        quick_add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        quick_add_btn.clicked.connect(self._quick_create_workout)

        top_layout.addLayout(brand_row)
        top_layout.addStretch()
        top_layout.addWidget(nav_box)
        top_layout.addStretch()
        top_layout.addWidget(self._goal_badge)
        top_layout.addWidget(quick_add_btn)

        # ---------- Основная рабочая область ----------
        workspace = QWidget()
        ws_layout = QVBoxLayout(workspace)
        ws_layout.setContentsMargins(20, 16, 20, 14)
        ws_layout.addWidget(self._stack)

        root_layout.addWidget(top_bar)
        root_layout.addWidget(workspace, stretch=1)
        self.setCentralWidget(root)

        self._journal_tab.workouts_changed.connect(self._on_data_updated)
        self._exercises_tab.exercises_changed.connect(self._on_data_updated)
        self._goals_tab.profile_saved.connect(self._update_status_bar)

        self._init_menu()
        self.switch_page(0)
        self._update_status_bar()

    def switch_page(self, index: int) -> None:
        """Переключает активный раздел приложения."""
        self._stack.setCurrentIndex(index)
        for idx, (btn, icon_kind) in enumerate(self._nav_buttons):
            active = idx == index
            btn.setChecked(active)
            btn.setIcon(make_nav_icon(icon_kind, color="#1D4ED8" if active else "#475569", size=16))

    def _quick_create_workout(self) -> None:
        self.switch_page(0)
        self._journal_tab.create_workout()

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
            "Добавлено 7 демонстрационных тренировок за последние 14 дней (включая план на сегодня).",
        )

    def _on_data_updated(self) -> None:
        self._goals_tab.refresh_progress_only()
        self._analytics_tab.refresh()
        self._update_status_bar()

    def _update_status_bar(self) -> None:
        ex_count = len(self._repo.list_exercises())
        all_w = self._repo.list_workouts()
        done_count = sum(1 for w in all_w if w.is_completed)
        profile = self._repo.get_profile()
        goal_text = GOAL_LABELS_RU[profile.goal]
        self._goal_badge.setText(f"Цель: {goal_text}")
        self.statusBar().showMessage(
            f"Справочник: {ex_count} упр.  •  Выполнено тренировок: {done_count} из {len(all_w)}  •  "
            f"Цель: {goal_text}  •  БД: {self._repo.db_path}"
        )

    def _show_about(self) -> None:
        QMessageBox.about(
            self,
            "О программе",
            "Дневник тренировок (Команда 5)\n"
            "Календарь и журнал тренировок с подходами, отметка выполнения, "
            "расчёт расхода калорий, норм под цель и графиков нагрузки.",
        )
