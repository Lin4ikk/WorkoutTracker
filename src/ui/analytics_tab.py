"""Вкладка аналитики: статистика за период и графики по дням и группам мышц (FR-06)."""

from __future__ import annotations

from datetime import date, timedelta

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDateEdit,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.domain.calculations import build_period_analytics
from src.storage.repository import WorkoutRepository
from .chart_widget import DailyCaloriesChart, MuscleGroupChart
from .widgets import create_kpi_card, from_qdate, style_table, to_qdate


class AnalyticsTab(QWidget):
    """Экран визуальных графиков нагрузки по дням и группам мышц."""

    def __init__(self, repo: WorkoutRepository, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._repo = repo

        # Заголовок страницы
        header_row = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        page_title = QLabel("Аналитика и графики")
        page_title.setObjectName("PageTitle")
        page_sub = QLabel("Динамика расхода калорий по дням и распределение нагрузки по группам мышц")
        page_sub.setObjectName("PageSubtitle")
        title_box.addWidget(page_title)
        title_box.addWidget(page_sub)
        header_row.addLayout(title_box)
        header_row.addStretch()

        # Карточка выбора периода
        filter_card = QFrame()
        filter_card.setObjectName("ToolbarCard")
        toolbar = QHBoxLayout(filter_card)
        toolbar.setContentsMargins(14, 10, 14, 10)
        toolbar.setSpacing(8)

        today = date.today()
        self._from_edit = QDateEdit()
        self._from_edit.setCalendarPopup(True)
        self._from_edit.setDisplayFormat("dd.MM.yyyy")
        self._from_edit.setDate(to_qdate(today - timedelta(days=13)))
        self._from_edit.dateChanged.connect(self.refresh)

        self._to_edit = QDateEdit()
        self._to_edit.setCalendarPopup(True)
        self._to_edit.setDisplayFormat("dd.MM.yyyy")
        self._to_edit.setDate(to_qdate(today))
        self._to_edit.dateChanged.connect(self.refresh)

        btn_7 = QPushButton("7 дней")
        btn_7.setObjectName("PillButton")
        btn_7.clicked.connect(lambda: self._set_days(7))
        btn_14 = QPushButton("14 дней")
        btn_14.setObjectName("PillButton")
        btn_14.clicked.connect(lambda: self._set_days(14))
        btn_30 = QPushButton("30 дней")
        btn_30.setObjectName("PillButton")
        btn_30.clicked.connect(lambda: self._set_days(30))

        toolbar.addWidget(QLabel("Период с:"))
        toolbar.addWidget(self._from_edit)
        toolbar.addWidget(QLabel("по:"))
        toolbar.addWidget(self._to_edit)
        toolbar.addSpacing(8)
        toolbar.addWidget(btn_7)
        toolbar.addWidget(btn_14)
        toolbar.addWidget(btn_30)
        toolbar.addStretch()

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        c1, self._kpi_workouts = create_kpi_card("Тренировок", accent="Blue")
        c2, self._kpi_calories = create_kpi_card("Сожжено калорий", accent="Green")
        c3, self._kpi_minutes = create_kpi_card("Общее время", accent="Amber")
        c4, self._kpi_sets = create_kpi_card("Всего подходов", accent="Purple")
        for c in (c1, c2, c3, c4):
            kpi_row.addWidget(c)

        charts_row = QHBoxLayout()
        charts_row.setSpacing(12)
        daily_frame = QFrame()
        daily_frame.setObjectName("Card")
        daily_box = QVBoxLayout(daily_frame)
        daily_box.setContentsMargins(12, 12, 12, 12)
        self._daily_chart = DailyCaloriesChart()
        daily_box.addWidget(self._daily_chart)

        muscle_frame = QFrame()
        muscle_frame.setObjectName("Card")
        muscle_box = QVBoxLayout(muscle_frame)
        muscle_box.setContentsMargins(12, 12, 12, 12)
        self._muscle_chart = MuscleGroupChart()
        muscle_box.addWidget(self._muscle_chart)

        charts_row.addWidget(daily_frame, stretch=11)
        charts_row.addWidget(muscle_frame, stretch=9)

        self._muscle_table = QTableWidget(0, 5)
        self._muscle_table.setHorizontalHeaderLabels(
            ["Группа мышц", "Калории (ккал)", "Доля (%)", "Подходов", "Время (мин)"]
        )
        style_table(self._muscle_table)
        self._muscle_table.setMaximumHeight(190)
        m_header = self._muscle_table.horizontalHeader()
        m_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in range(1, 5):
            m_header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        layout.addLayout(header_row)
        layout.addWidget(filter_card)
        layout.addLayout(kpi_row)
        layout.addLayout(charts_row, stretch=1)
        layout.addWidget(self._muscle_table)

        self.refresh()

    def _set_days(self, days: int) -> None:
        today = date.today()
        self._from_edit.blockSignals(True)
        self._to_edit.blockSignals(True)
        self._from_edit.setDate(to_qdate(today - timedelta(days=days - 1)))
        self._to_edit.setDate(to_qdate(today))
        self._from_edit.blockSignals(False)
        self._to_edit.blockSignals(False)
        self.refresh()

    def refresh(self) -> None:
        """Пересчитывает аналитику и обновляет оба графика и таблицу."""
        start_d = from_qdate(self._from_edit.date())
        end_d = from_qdate(self._to_edit.date())
        if end_d < start_d:
            end_d = start_d

        workouts = self._repo.list_workouts(start_date=start_d, end_date=end_d)
        analytics = build_period_analytics(workouts, start_date=start_d, end_date=end_d)

        self._kpi_workouts.setText(str(analytics.workouts_count))
        self._kpi_calories.setText(f"{analytics.total_calories:.1f} ккал")
        self._kpi_minutes.setText(f"{analytics.total_duration_min:.1f} мин")
        self._kpi_sets.setText(str(analytics.total_sets))

        self._daily_chart.set_data(analytics.daily_points)
        self._muscle_chart.set_data(analytics.muscle_stats)

        self._muscle_table.setRowCount(len(analytics.muscle_stats))
        for row, stat in enumerate(analytics.muscle_stats):
            vals = [
                stat.muscle_group,
                f"{stat.calories:.1f}",
                f"{stat.share_percent:.1f}%",
                str(stat.total_sets),
                f"{stat.duration_min:.1f}",
            ]
            for col, text in enumerate(vals):
                item = QTableWidgetItem(text)
                if col > 0:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self._muscle_table.setItem(row, col, item)
