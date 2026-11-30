"""Главное окно приложения «Дневник тренировок» с боковой панелью навигации."""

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
    """Корневое окно с тёмной боковой панелью навигации и светлой рабочей областью."""

    def __init__(self, repo: WorkoutRepository) -> None:
        super().__init__()
        self._repo = repo
        self.setWindowTitle("Дневник тренировок — Учёт тренировок и упражнений")
        self.resize(1220, 790)

        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ---------- Левая боковая панель ----------
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(250)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(16, 20, 16, 16)
        side_layout.setSpacing(10)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)
        logo = QLabel()
        logo.setFixedSize(40, 40)
        logo.setStyleSheet("background-color: #2563EB; border-radius: 10px;")
        logo.setPixmap(make_nav_icon("exercises", color="#FFFFFF", size=22).pixmap(22, 22))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        brand_text = QVBoxLayout()
        brand_text.setSpacing(1)
        brand_title = QLabel("Дневник тренировок")
        brand_title.setObjectName("BrandTitle")
        brand_sub = QLabel("Учёт нагрузок и целей")
        brand_sub.setObjectName("BrandSub")
        brand_text.addWidget(brand_title)
        brand_text.addWidget(brand_sub)

        brand_row.addWidget(logo)
        brand_row.addLayout(brand_text, stretch=1)
        side_layout.addLayout(brand_row)
        side_layout.addSpacing(12)

        nav_caption = QLabel("НАВИГАЦИЯ")
        nav_caption.setObjectName("SidebarSection")
        side_layout.addWidget(nav_caption)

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
            ("Журнал и тренировка", "journal"),
            ("Справочник упражнений", "exercises"),
            ("Цели и норма", "goals"),
            ("Аналитика и графики", "analytics"),
        ]
        for idx, (label, icon_kind) in enumerate(nav_items):
            btn = QPushButton(f"  {label}")
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.setIconSize(QSize(18, 18))
            btn.clicked.connect(lambda _checked=False, i=idx: self.switch_page(i))
            self._nav_group.addButton(btn, idx)
            self._nav_buttons.append((btn, icon_kind))
            side_layout.addWidget(btn)

        side_layout.addStretch()

        # Нижняя карточка статуса в сайдбаре
        summary_card = QFrame()
        summary_card.setObjectName("SidebarCard")
        card_layout = QVBoxLayout(summary_card)
        card_layout.setContentsMargins(14, 12, 14, 12)
        card_layout.setSpacing(6)

        cap_lbl = QLabel("АКТИВНАЯ ЦЕЛЬ")
        cap_lbl.setObjectName("SidebarCardCaption")
        self._sidebar_goal = QLabel()
        self._sidebar_goal.setObjectName("SidebarCardGoal")
        self._sidebar_meta = QLabel()
        self._sidebar_meta.setObjectName("SidebarCardMeta")

        demo_side_btn = QPushButton("Загрузить демо (14 дн.)")
        demo_side_btn.setObjectName("SidebarActionBtn")
        demo_side_btn.clicked.connect(self._load_demo_from_menu)

        card_layout.addWidget(cap_lbl)
        card_layout.addWidget(self._sidebar_goal)
        card_layout.addWidget(self._sidebar_meta)
        card_layout.addSpacing(4)
        card_layout.addWidget(demo_side_btn)
        side_layout.addWidget(summary_card)

        # ---------- Правая рабочая область ----------
        workspace = QWidget()
        ws_layout = QVBoxLayout(workspace)
        ws_layout.setContentsMargins(20, 16, 20, 14)
        ws_layout.addWidget(self._stack)

        root_layout.addWidget(sidebar)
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
            btn.setIcon(make_nav_icon(icon_kind, color="#FFFFFF" if active else "#94A3B8", size=18))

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
        self._sidebar_goal.setText(goal_text)
        self._sidebar_meta.setText(f"{ex_count} упр. • {w_count} трен.")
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
