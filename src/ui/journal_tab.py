"""Главный экран: интерактивный календарь, карточки тренировок и отметка выполнения (FR-02, FR-03, FR-05, FR-07)."""

from __future__ import annotations

import calendar
from datetime import date, timedelta

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from src.domain.models import Workout
from src.storage.repository import WorkoutRepository
from .calendar_widget import WorkoutCalendarWidget
from .widgets import create_kpi_card
from .workout_card import WorkoutCard
from .workout_dialog import WorkoutDialog

_MONTHS_GENITIVE_RU: tuple[str, ...] = (
    "",
    "января",
    "февраля",
    "марта",
    "апреля",
    "мая",
    "июня",
    "июля",
    "августа",
    "сентября",
    "октября",
    "ноября",
    "декабря",
)
_MONTHS_NOM_RU: tuple[str, ...] = (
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


class JournalTab(QWidget):
    """Интерактивный календарь и список тренировок в виде удобных карточек."""

    workouts_changed = Signal()

    def __init__(self, repo: WorkoutRepository, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._repo = repo
        self._view_mode: str = "month"  # "day" | "month" | "7d" | "all"
        self._cards: list[WorkoutCard] = []

        # ---------- Левая колонка: Календарь + сводка месяца ----------
        left_col = QVBoxLayout()
        left_col.setSpacing(12)

        self._calendar = WorkoutCalendarWidget()
        self._calendar.date_selected.connect(self._on_calendar_date_selected)
        self._calendar.month_changed.connect(self._on_calendar_month_changed)

        summary_grid = QGridLayout()
        summary_grid.setSpacing(10)
        c_done, self._kpi_done = create_kpi_card("Выполнено", accent="Green", icon_kind="check")
        c_plan, self._kpi_planned = create_kpi_card("Запланировано", accent="Amber", icon_kind="calendar")
        c_kcal, self._kpi_calories = create_kpi_card("Сожжено ккал", accent="Green", icon_kind="flame")
        c_min, self._kpi_minutes = create_kpi_card("Минут за месяц", accent="Blue", icon_kind="clock")
        summary_grid.addWidget(c_done, 0, 0)
        summary_grid.addWidget(c_plan, 0, 1)
        summary_grid.addWidget(c_kcal, 1, 0)
        summary_grid.addWidget(c_min, 1, 1)

        demo_btn = QPushButton("Загрузить демо-тренировки (14 дн.)")
        demo_btn.setObjectName("PillButton")
        demo_btn.clicked.connect(self._seed_demo)

        left_widget = QWidget()
        left_widget.setFixedWidth(370)
        left_widget.setLayout(left_col)
        left_col.addWidget(self._calendar)
        left_col.addLayout(summary_grid)
        left_col.addWidget(demo_btn)
        left_col.addStretch()

        # ---------- Правая колонка: управление + список карточек ----------
        right_col = QVBoxLayout()
        right_col.setSpacing(12)

        top_bar = QFrame()
        top_bar.setObjectName("ToolbarCard")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(16, 12, 16, 12)
        top_layout.setSpacing(10)

        heading_col = QVBoxLayout()
        heading_col.setSpacing(2)
        self._list_heading = QLabel("Тренировки")
        self._list_heading.setObjectName("SectionTitle")
        self._list_subheading = QLabel("Нажмите на день в календаре или переключайте период")
        self._list_subheading.setObjectName("MutedLabel")
        heading_col.addWidget(self._list_heading)
        heading_col.addWidget(self._list_subheading)

        mode_group = QButtonGroup(self)
        mode_group.setExclusive(True)
        self._mode_buttons: dict[str, QPushButton] = {}
        for mode_id, label in (
            ("day", "День"),
            ("month", "Весь месяц"),
            ("7d", "7 дней"),
            ("all", "Всё"),
        ):
            btn = QPushButton(label)
            btn.setObjectName("PillButton")
            btn.setCheckable(True)
            btn.clicked.connect(lambda _c=False, m=mode_id: self._set_view_mode(m))
            mode_group.addButton(btn)
            self._mode_buttons[mode_id] = btn

        self._mode_buttons[self._view_mode].setChecked(True)

        add_btn = QPushButton("+ Новая тренировка")
        add_btn.setObjectName("PrimaryButton")
        add_btn.clicked.connect(self.create_workout)

        top_layout.addLayout(heading_col)
        top_layout.addStretch()
        for mode_id in ("day", "month", "7d", "all"):
            top_layout.addWidget(self._mode_buttons[mode_id])
        top_layout.addSpacing(4)
        top_layout.addWidget(add_btn)

        # Прокручиваемый список карточек тренировок
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._cards_host = QWidget()
        self._cards_layout = QVBoxLayout(self._cards_host)
        self._cards_layout.setContentsMargins(2, 2, 6, 8)
        self._cards_layout.setSpacing(12)
        self._scroll.setWidget(self._cards_host)

        right_col.addWidget(top_bar)
        right_col.addWidget(self._scroll, stretch=1)

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(16)
        root.addWidget(left_widget)
        root.addLayout(right_col, stretch=1)

        self.refresh()

    def _on_calendar_date_selected(self, _selected: date) -> None:
        self._view_mode = "day"
        self._mode_buttons["day"].setChecked(True)
        self.refresh()

    def _on_calendar_month_changed(self, _year: int, _month: int) -> None:
        self.refresh()

    def _set_view_mode(self, mode: str) -> None:
        self._view_mode = mode
        self._mode_buttons[mode].setChecked(True)
        self.refresh()

    def refresh(self) -> None:
        """Обновляет точки на календаре, сводку месяца и список карточек."""
        all_workouts = self._repo.list_workouts()
        markers: dict[date, list[int]] = {}
        for w in all_workouts:
            bucket = markers.setdefault(w.workout_date, [0, 0])
            if w.is_completed:
                bucket[0] += 1
            else:
                bucket[1] += 1
        self._calendar.set_workout_markers({d: (v[0], v[1]) for d, v in markers.items()})

        year, month = self._calendar.display_year_month
        last_day = calendar.monthrange(year, month)[1]
        month_start = date(year, month, 1)
        month_end = date(year, month, last_day)
        month_workouts = [w for w in all_workouts if month_start <= w.workout_date <= month_end]

        done_list = [w for w in month_workouts if w.is_completed]
        plan_list = [w for w in month_workouts if not w.is_completed]
        self._kpi_done.setText(str(len(done_list)))
        self._kpi_planned.setText(str(len(plan_list)))
        self._kpi_calories.setText(f"{sum(w.total_calories for w in done_list):.0f}")
        self._kpi_minutes.setText(f"{sum(w.total_duration_min for w in done_list):.0f}")

        # Фильтрация карточек по текущему режиму просмотра
        selected = self._calendar.selected_date
        if self._view_mode == "day":
            shown = [w for w in all_workouts if w.workout_date == selected]
            self._list_heading.setText(
                f"Тренировки на {selected.day} {_MONTHS_GENITIVE_RU[selected.month]} {selected.year}"
            )
            self._list_subheading.setText("Нажмите «✓ Выполнена» после завершения тренировки или добавьте новую")
        elif self._view_mode == "month":
            shown = month_workouts
            self._list_heading.setText(f"Тренировки за {_MONTHS_NOM_RU[month].lower()} {year}")
            self._list_subheading.setText(
                f"Показано записей: {len(shown)} • Кликните любой день на календаре для фильтрации"
            )
        elif self._view_mode == "7d":
            today = date.today()
            start_7 = today - timedelta(days=6)
            shown = [w for w in all_workouts if start_7 <= w.workout_date <= today]
            self._list_heading.setText("Тренировки за последние 7 дней")
            self._list_subheading.setText(
                f"Период: {start_7.strftime('%d.%m.%Y')} — {today.strftime('%d.%m.%Y')}"
            )
        else:
            shown = all_workouts
            self._list_heading.setText("Все тренировки")
            self._list_subheading.setText(f"Всего записей в журнале: {len(shown)}")

        self._render_cards(shown)

    def _render_cards(self, workouts: list[Workout]) -> None:
        while self._cards_layout.count():
            item = self._cards_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self._cards.clear()

        if not workouts:
            empty = QFrame()
            empty.setObjectName("Card")
            e_layout = QVBoxLayout(empty)
            e_layout.setContentsMargins(28, 36, 28, 36)
            e_layout.setSpacing(10)
            e_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            title = QLabel("На выбранный период тренировок нет")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            title.setStyleSheet("font-size: 16px; font-weight: 700; color: #0F172A;")

            desc = QLabel(
                "Добавьте тренировку на выбранную дату или загрузите готовые демо-тренировки."
            )
            desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
            desc.setObjectName("MutedLabel")

            btn_row = QHBoxLayout()
            btn_row.setSpacing(10)
            btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

            add_here = QPushButton(
                f"+ Добавить на {self._calendar.selected_date.strftime('%d.%m.%Y')}"
            )
            add_here.setObjectName("PrimaryButton")
            add_here.clicked.connect(self.create_workout)

            demo_here = QPushButton("Загрузить демо-данные")
            demo_here.setObjectName("PillButton")
            demo_here.clicked.connect(self._seed_demo)

            btn_row.addWidget(add_here)
            btn_row.addWidget(demo_here)

            e_layout.addWidget(title)
            e_layout.addWidget(desc)
            e_layout.addSpacing(6)
            e_layout.addLayout(btn_row)
            self._cards_layout.addWidget(empty)
            self._cards_layout.addStretch()
            return

        for workout in workouts:
            card = WorkoutCard(workout)
            card.toggle_completed.connect(self._toggle_workout_completed)
            card.edit_requested.connect(self._edit_workout_by_id)
            card.delete_requested.connect(self._delete_workout_by_id)
            self._cards.append(card)
            self._cards_layout.addWidget(card)
        self._cards_layout.addStretch()

    def _toggle_workout_completed(self, workout_id: int, new_state: bool) -> None:
        self._repo.set_workout_completed(workout_id, new_state)
        self.refresh()
        self.workouts_changed.emit()

    def create_workout(self) -> None:
        """Открывает диалог создания новой тренировки на выбранную в календаре дату."""
        exercises = self._repo.list_exercises()
        if not exercises:
            QMessageBox.warning(
                self,
                "Пустой справочник",
                "Сначала добавьте хотя бы одно упражнение в разделе «Упражнения».",
            )
            return

        dialog = WorkoutDialog(
            exercises=exercises,
            default_date=self._calendar.selected_date,
            parent=self,
        )
        if dialog.exec() != WorkoutDialog.DialogCode.Accepted:
            return
        w_date, title, notes, entries, is_completed = dialog.values()
        self._repo.create_workout(
            w_date, title, notes, entries, is_completed=is_completed
        )
        self._calendar.select_date(w_date, emit_signal=False)
        self.refresh()
        self.workouts_changed.emit()

    def _edit_workout_by_id(self, workout_id: int) -> None:
        workout = self._repo.get_workout(workout_id)
        if workout is None or workout.id is None:
            return
        exercises = self._repo.list_exercises()
        dialog = WorkoutDialog(exercises=exercises, workout=workout, parent=self)
        if dialog.exec() != WorkoutDialog.DialogCode.Accepted:
            return
        w_date, title, notes, entries, is_completed = dialog.values()
        self._repo.update_workout(
            workout.id, w_date, title, notes, entries, is_completed=is_completed
        )
        self._calendar.select_date(w_date, emit_signal=False)
        self.refresh()
        self.workouts_changed.emit()

    def _delete_workout_by_id(self, workout_id: int) -> None:
        workout = self._repo.get_workout(workout_id)
        if workout is None or workout.id is None:
            return
        answer = QMessageBox.question(
            self,
            "Удалить тренировку?",
            f"Удалить запись «{workout.title}» от {workout.workout_date.strftime('%d.%m.%Y')}?",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self._repo.delete_workout(workout.id)
        self.refresh()
        self.workouts_changed.emit()

    def _seed_demo(self) -> None:
        answer = QMessageBox.question(
            self,
            "Загрузить демо-данные?",
            "Добавить 7 демонстрационных тренировок за последние 14 дней (включая план на сегодня)?",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self._repo.seed_demo_workouts()
        self._calendar.jump_to_today()
        self._set_view_mode("month")
        self.workouts_changed.emit()
