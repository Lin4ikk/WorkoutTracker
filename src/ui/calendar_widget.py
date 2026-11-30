"""Интерактивный календарь тренировок с индикацией выполненных и запланированных дней."""

from __future__ import annotations

import calendar
from datetime import date

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

_MONTHS_RU: tuple[str, ...] = (
    "",
    "Январь",
    "Февраль",
    "Март",
    "Апрель",
    "Май",
    "Июнь",
    "Июль",
    "Август",
    "Сентябрь",
    "Октябрь",
    "Ноябрь",
    "Декабрь",
)
_WEEKDAYS_RU: tuple[str, ...] = ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс")


class _DayCellButton(QPushButton):
    """Кнопка одного календарного дня с точками статуса тренировок."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.cell_date: date | None = None
        self.in_current_month: bool = True
        self.is_today: bool = False
        self.is_selected: bool = False
        self.done_count: int = 0
        self.planned_count: int = 0
        self.setFixedHeight(42)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def configure(
        self,
        cell_date: date,
        *,
        in_current_month: bool,
        is_today: bool,
        is_selected: bool,
        done_count: int,
        planned_count: int,
    ) -> None:
        self.cell_date = cell_date
        self.in_current_month = in_current_month
        self.is_today = is_today
        self.is_selected = is_selected
        self.done_count = done_count
        self.planned_count = planned_count
        self.setText(str(cell_date.day))
        self.update()

    def paintEvent(self, event: object) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(2.0, 2.0, float(self.width()) - 4.0, float(self.height()) - 4.0)

        if self.is_selected:
            painter.setBrush(QColor("#2563EB"))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(rect, 9.0, 9.0)
        elif self.underMouse():
            painter.setBrush(QColor("#EFF6FF"))
            painter.setPen(QPen(QColor("#BFDBFE"), 1.0))
            painter.drawRoundedRect(rect, 9.0, 9.0)
        elif self.is_today:
            painter.setBrush(QColor("#F8FAFC"))
            painter.setPen(QPen(QColor("#2563EB"), 1.5))
            painter.drawRoundedRect(rect, 9.0, 9.0)
        elif self.done_count > 0 and self.in_current_month:
            painter.setBrush(QColor("#F0FDF4"))
            painter.setPen(QPen(QColor("#BBF7D0"), 1.0))
            painter.drawRoundedRect(rect, 9.0, 9.0)
        elif self.planned_count > 0 and self.in_current_month:
            painter.setBrush(QColor("#FFFBEB"))
            painter.setPen(QPen(QColor("#FDE68A"), 1.0))
            painter.drawRoundedRect(rect, 9.0, 9.0)

        if self.is_selected:
            text_color = QColor("#FFFFFF")
        elif not self.in_current_month:
            text_color = QColor("#94A3B8")
        elif self.is_today:
            text_color = QColor("#1D4ED8")
        else:
            text_color = QColor("#0F172A")

        font = QFont("Segoe UI", 10, QFont.Weight.Bold if (self.is_selected or self.is_today) else QFont.Weight.DemiBold)
        painter.setFont(font)
        painter.setPen(text_color)
        num_rect = QRectF(rect.x(), rect.y() + 2.0, rect.width(), rect.height() - 12.0)
        painter.drawText(num_rect, Qt.AlignmentFlag.AlignCenter, self.text())

        # Индикаторы тренировок внизу ячейки
        dots: list[QColor] = []
        if self.done_count > 0:
            dots.append(QColor("#FFFFFF" if self.is_selected else "#10B981"))
        if self.planned_count > 0:
            dots.append(QColor("#FDE68A" if self.is_selected else "#F59E0B"))

        if dots:
            dot_r = 3.0
            gap = 8.0
            total_w = (len(dots) - 1) * gap
            start_x = rect.center().x() - total_w / 2.0
            dot_y = rect.bottom() - 7.5
            painter.setPen(Qt.PenStyle.NoPen)
            for idx, col in enumerate(dots):
                painter.setBrush(col)
                painter.drawEllipse(QRectF(start_x + idx * gap - dot_r, dot_y - dot_r, dot_r * 2, dot_r * 2))


class WorkoutCalendarWidget(QFrame):
    """Месячный календарь с выбором даты и цветовыми метками статуса тренировок."""

    date_selected = Signal(object)  # datetime.date
    month_changed = Signal(int, int)  # year, month

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("CalendarCard")
        today = date.today()
        self._display_year = today.year
        self._display_month = today.month
        self._selected_date = today
        self._day_counts: dict[date, tuple[int, int]] = {}  # date -> (done, planned)

        root = QVBoxLayout(self)
        root.setContentsMargins(14, 14, 14, 12)
        root.setSpacing(10)

        # Заголовок с переключением месяца
        nav_row = QHBoxLayout()
        prev_btn = QPushButton("◀")
        prev_btn.setFixedWidth(34)
        prev_btn.setObjectName("PillButton")
        prev_btn.clicked.connect(lambda: self._shift_month(-1))

        next_btn = QPushButton("▶")
        next_btn.setFixedWidth(34)
        next_btn.setObjectName("PillButton")
        next_btn.clicked.connect(lambda: self._shift_month(1))

        self._month_label = QLabel()
        self._month_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._month_label.setStyleSheet("font-size: 15px; font-weight: 700; color: #0F172A;")

        today_btn = QPushButton("Сегодня")
        today_btn.setObjectName("PillButton")
        today_btn.clicked.connect(self.jump_to_today)

        nav_row.addWidget(prev_btn)
        nav_row.addWidget(self._month_label, stretch=1)
        nav_row.addWidget(next_btn)
        nav_row.addSpacing(6)
        nav_row.addWidget(today_btn)
        root.addLayout(nav_row)

        # Сетка дней недели и 42 ячеек (6 недель)
        grid = QGridLayout()
        grid.setSpacing(3)
        for col, name in enumerate(_WEEKDAYS_RU):
            lbl = QLabel(name)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(
                "color: #EF4444; font-size: 11px; font-weight: 700;"
                if col >= 5
                else "color: #64748B; font-size: 11px; font-weight: 700;"
            )
            grid.addWidget(lbl, 0, col)

        self._cells: list[_DayCellButton] = []
        for row in range(1, 7):
            for col in range(7):
                btn = _DayCellButton()
                btn.clicked.connect(lambda _c=False, b=btn: self._on_cell_clicked(b))
                self._cells.append(btn)
                grid.addWidget(btn, row, col)
        root.addLayout(grid)

        # Легенда
        legend = QHBoxLayout()
        legend.setSpacing(12)
        dot_done = QLabel("● Выполнена")
        dot_done.setStyleSheet("color: #059669; font-size: 11px; font-weight: 600;")
        dot_plan = QLabel("● Запланирована")
        dot_plan.setStyleSheet("color: #D97706; font-size: 11px; font-weight: 600;")
        dot_today = QLabel("□ Сегодня")
        dot_today.setStyleSheet("color: #2563EB; font-size: 11px; font-weight: 600;")
        legend.addWidget(dot_done)
        legend.addWidget(dot_plan)
        legend.addWidget(dot_today)
        legend.addStretch()
        root.addLayout(legend)

        self._rebuild_grid()

    @property
    def selected_date(self) -> date:
        """Текущая выбранная дата на календаре."""
        return self._selected_date

    @property
    def display_year_month(self) -> tuple[int, int]:
        """Текущий отображаемый год и месяц."""
        return self._display_year, self._display_month

    def set_workout_markers(self, day_counts: dict[date, tuple[int, int]]) -> None:
        """Обновляет карту статусов по датам: `{date: (done_count, planned_count)}`."""
        self._day_counts = day_counts
        self._rebuild_grid()

    def select_date(self, target: date, *, emit_signal: bool = True) -> None:
        """Выделяет дату (и при необходимости переключает месяц)."""
        self._selected_date = target
        if target.year != self._display_year or target.month != self._display_month:
            self._display_year = target.year
            self._display_month = target.month
            self.month_changed.emit(self._display_year, self._display_month)
        self._rebuild_grid()
        if emit_signal:
            self.date_selected.emit(target)

    def jump_to_today(self) -> None:
        """Переходит к сегодняшнему дню."""
        self.select_date(date.today(), emit_signal=True)

    def _shift_month(self, delta: int) -> None:
        month = self._display_month + delta
        year = self._display_year
        if month < 1:
            month = 12
            year -= 1
        elif month > 12:
            month = 1
            year += 1
        self._display_year = year
        self._display_month = month
        self._rebuild_grid()
        self.month_changed.emit(year, month)

    def _on_cell_clicked(self, btn: _DayCellButton) -> None:
        if btn.cell_date is not None:
            self.select_date(btn.cell_date, emit_signal=True)

    def _rebuild_grid(self) -> None:
        self._month_label.setText(f"{_MONTHS_RU[self._display_month]} {self._display_year}")
        cal = calendar.Calendar(firstweekday=0)
        month_dates = list(cal.itermonthdates(self._display_year, self._display_month))

        # Дополняем ровно до 42 дней (6 недель), если месяц занял 4 или 5 недель
        while len(month_dates) < 42:
            last = month_dates[-1]
            from datetime import timedelta

            month_dates.append(last + timedelta(days=1))

        today = date.today()
        for btn, cell_date in zip(self._cells, month_dates[:42]):
            done_cnt, plan_cnt = self._day_counts.get(cell_date, (0, 0))
            btn.configure(
                cell_date,
                in_current_month=(cell_date.month == self._display_month),
                is_today=(cell_date == today),
                is_selected=(cell_date == self._selected_date),
                done_count=done_cnt,
                planned_count=plan_cnt,
            )
