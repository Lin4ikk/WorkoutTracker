"""Вкладка журнала тренировок за период с созданием, изменением и удалением (FR-02, FR-03, FR-05, FR-07)."""

from __future__ import annotations

from datetime import date, timedelta

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDateEdit,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.domain.models import Workout
from src.storage.repository import WorkoutRepository
from .widgets import (
    MuscleBadgeDelegate,
    create_kpi_card,
    from_qdate,
    style_table,
    to_qdate,
)
from .workout_dialog import WorkoutDialog


class JournalTab(QWidget):
    """Журнал тренировок за выбранный период и детализация подходов."""

    workouts_changed = Signal()

    def __init__(self, repo: WorkoutRepository, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._repo = repo
        self._workouts: list[Workout] = []

        # Заголовок страницы + главные кнопки действий
        header_row = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        page_title = QLabel("Журнал тренировок")
        page_title.setObjectName("PageTitle")
        page_sub = QLabel("Создавайте тренировки с подходами, отслеживайте расход ккал и историю за период")
        page_sub.setObjectName("PageSubtitle")
        title_box.addWidget(page_title)
        title_box.addWidget(page_sub)

        new_btn = QPushButton("+ Новая тренировка")
        new_btn.setObjectName("PrimaryButton")
        new_btn.clicked.connect(self._create_workout)

        edit_btn = QPushButton("Редактировать")
        edit_btn.clicked.connect(self._edit_selected)

        del_btn = QPushButton("Удалить")
        del_btn.setObjectName("DangerButton")
        del_btn.clicked.connect(self._delete_selected)

        header_row.addLayout(title_box)
        header_row.addStretch()
        header_row.addWidget(edit_btn)
        header_row.addWidget(del_btn)
        header_row.addWidget(new_btn)

        # Карточка фильтрации периода
        filter_card = QFrame()
        filter_card.setObjectName("ToolbarCard")
        toolbar = QHBoxLayout(filter_card)
        toolbar.setContentsMargins(14, 10, 14, 10)
        toolbar.setSpacing(8)

        today = date.today()
        self._from_edit = QDateEdit()
        self._from_edit.setCalendarPopup(True)
        self._from_edit.setDisplayFormat("dd.MM.yyyy")
        self._from_edit.setDate(to_qdate(today - timedelta(days=29)))
        self._from_edit.dateChanged.connect(self.refresh)

        self._to_edit = QDateEdit()
        self._to_edit.setCalendarPopup(True)
        self._to_edit.setDisplayFormat("dd.MM.yyyy")
        self._to_edit.setDate(to_qdate(today))
        self._to_edit.dateChanged.connect(self.refresh)

        btn_7d = QPushButton("7 дней")
        btn_7d.setObjectName("PillButton")
        btn_7d.clicked.connect(lambda: self._apply_preset_days(7))

        btn_30d = QPushButton("30 дней")
        btn_30d.setObjectName("PillButton")
        btn_30d.clicked.connect(lambda: self._apply_preset_days(30))

        btn_all = QPushButton("Всё время")
        btn_all.setObjectName("PillButton")
        btn_all.clicked.connect(self._apply_all_time)

        demo_btn = QPushButton("Демо-данные")
        demo_btn.setObjectName("PillButton")
        demo_btn.setToolTip("Добавить 7 демонстрационных тренировок за последние 14 дней")
        demo_btn.clicked.connect(self._seed_demo)

        toolbar.addWidget(QLabel("Период с:"))
        toolbar.addWidget(self._from_edit)
        toolbar.addWidget(QLabel("по:"))
        toolbar.addWidget(self._to_edit)
        toolbar.addSpacing(8)
        toolbar.addWidget(btn_7d)
        toolbar.addWidget(btn_30d)
        toolbar.addWidget(btn_all)
        toolbar.addStretch()
        toolbar.addWidget(demo_btn)

        # KPI строка за период
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        card1, self._kpi_count = create_kpi_card("Тренировок за период", accent="Blue")
        card2, self._kpi_sets = create_kpi_card("Всего подходов", accent="Purple")
        card3, self._kpi_minutes = create_kpi_card("Суммарное время", accent="Amber")
        card4, self._kpi_calories = create_kpi_card("Расход калорий", accent="Green")
        for card in (card1, card2, card3, card4):
            kpi_row.addWidget(card)

        # Таблица тренировок
        self._workouts_table = QTableWidget(0, 6)
        self._workouts_table.setHorizontalHeaderLabels(
            ["Дата", "Название тренировки", "Упражнений", "Подходов", "Время (мин)", "Расход (ккал)"]
        )
        style_table(self._workouts_table)
        w_header = self._workouts_table.horizontalHeader()
        w_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for col in (0, 2, 3, 4, 5):
            w_header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)
        self._workouts_table.itemSelectionChanged.connect(self._show_selected_details)
        self._workouts_table.itemDoubleClicked.connect(lambda _item: self._edit_selected())

        # Нижняя панель деталей выбранной тренировки
        details_box = QFrame()
        details_box.setObjectName("Card")
        details_layout = QVBoxLayout(details_box)
        details_layout.setContentsMargins(16, 14, 16, 14)
        details_layout.setSpacing(8)

        self._detail_title = QLabel("Выберите тренировку в списке выше для просмотра подходов")
        self._detail_title.setObjectName("SectionTitle")
        self._detail_notes = QLabel("")
        self._detail_notes.setObjectName("MutedLabel")

        self._entries_table = QTableWidget(0, 7)
        self._entries_table.setHorizontalHeaderLabels(
            ["Упражнение", "Группа мышц", "Подходы", "Повт.", "Вес (кг)", "Время (мин)", "Ккал"]
        )
        style_table(self._entries_table)
        self._entries_table.setItemDelegateForColumn(1, MuscleBadgeDelegate(self._entries_table))
        e_header = self._entries_table.horizontalHeader()
        e_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in range(1, 7):
            e_header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)

        details_layout.addWidget(self._detail_title)
        details_layout.addWidget(self._detail_notes)
        details_layout.addWidget(self._entries_table)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(self._workouts_table)
        splitter.addWidget(details_box)
        splitter.setSizes([310, 250])

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        layout.addLayout(header_row)
        layout.addWidget(filter_card)
        layout.addLayout(kpi_row)
        layout.addWidget(splitter, stretch=1)

        self.refresh()

    def _apply_preset_days(self, days: int) -> None:
        today = date.today()
        self._from_edit.blockSignals(True)
        self._to_edit.blockSignals(True)
        self._from_edit.setDate(to_qdate(today - timedelta(days=days - 1)))
        self._to_edit.setDate(to_qdate(today))
        self._from_edit.blockSignals(False)
        self._to_edit.blockSignals(False)
        self.refresh()

    def _apply_all_time(self) -> None:
        all_workouts = self._repo.list_workouts()
        today = date.today()
        if all_workouts:
            min_d = min(w.workout_date for w in all_workouts)
            max_d = max(today, max(w.workout_date for w in all_workouts))
        else:
            min_d = today - timedelta(days=365)
            max_d = today

        self._from_edit.blockSignals(True)
        self._to_edit.blockSignals(True)
        self._from_edit.setDate(to_qdate(min_d))
        self._to_edit.setDate(to_qdate(max_d))
        self._from_edit.blockSignals(False)
        self._to_edit.blockSignals(False)
        self.refresh()

    def refresh(self) -> None:
        """Обновляет список тренировок за выбранный период и KPI."""
        start_d = from_qdate(self._from_edit.date())
        end_d = from_qdate(self._to_edit.date())
        if end_d < start_d:
            end_d = start_d

        self._workouts = self._repo.list_workouts(start_date=start_d, end_date=end_d)
        self._workouts_table.setRowCount(len(self._workouts))

        total_sets = 0
        total_min = 0.0
        total_kcal = 0.0

        for row, w in enumerate(self._workouts):
            total_sets += w.total_sets
            total_min += w.total_duration_min
            total_kcal += w.total_calories

            vals = [
                w.workout_date.strftime("%d.%m.%Y"),
                w.title,
                str(len(w.entries)),
                str(w.total_sets),
                f"{w.total_duration_min:.1f}",
                f"{w.total_calories:.1f}",
            ]
            for col, text in enumerate(vals):
                item = QTableWidgetItem(text)
                if col != 1:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self._workouts_table.setItem(row, col, item)

        self._kpi_count.setText(str(len(self._workouts)))
        self._kpi_sets.setText(str(total_sets))
        self._kpi_minutes.setText(f"{total_min:.1f} мин")
        self._kpi_calories.setText(f"{total_kcal:.1f} ккал")

        if self._workouts:
            self._workouts_table.selectRow(0)
        else:
            self._show_selected_details()

    def _selected_workout(self) -> Workout | None:
        row = self._workouts_table.currentRow()
        if 0 <= row < len(self._workouts):
            return self._workouts[row]
        return None

    def _show_selected_details(self) -> None:
        workout = self._selected_workout()
        if workout is None:
            self._detail_title.setText("Нет тренировок за выбранный период")
            self._detail_notes.setText("Нажмите «+ Новая тренировка» или «Демо-данные».")
            self._entries_table.setRowCount(0)
            return

        self._detail_title.setText(
            f"{workout.title} — {workout.workout_date.strftime('%d.%m.%Y')} "
            f"(итого: {workout.total_calories:.1f} ккал, {workout.total_duration_min:.1f} мин)"
        )
        self._detail_notes.setText(
            f"Заметка: {workout.notes}" if workout.notes else "Заметка: не указана"
        )

        self._entries_table.setRowCount(len(workout.entries))
        for row, entry in enumerate(workout.entries):
            vals = [
                entry.exercise_name,
                entry.muscle_group,
                str(entry.sets_count),
                str(entry.reps),
                f"{entry.weight_kg:.1f}",
                f"{entry.duration_min:.1f}",
                f"{entry.calories_burned:.1f}",
            ]
            for col, text in enumerate(vals):
                item = QTableWidgetItem(text)
                if col >= 2:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self._entries_table.setItem(row, col, item)

    def _create_workout(self) -> None:
        exercises = self._repo.list_exercises()
        if not exercises:
            QMessageBox.warning(
                self,
                "Пустой справочник",
                "Сначала добавьте хотя бы одно упражнение в разделе «Справочник упражнений».",
            )
            return

        dialog = WorkoutDialog(exercises=exercises, parent=self)
        if dialog.exec() != WorkoutDialog.DialogCode.Accepted:
            return
        w_date, title, notes, entries = dialog.values()
        self._repo.create_workout(w_date, title, notes, entries)
        self._ensure_date_in_filter(w_date)

        self.refresh()
        self.workouts_changed.emit()

    def _ensure_date_in_filter(self, target_date: date) -> None:
        if target_date < from_qdate(self._from_edit.date()):
            self._from_edit.blockSignals(True)
            self._from_edit.setDate(to_qdate(target_date))
            self._from_edit.blockSignals(False)
        if target_date > from_qdate(self._to_edit.date()):
            self._to_edit.blockSignals(True)
            self._to_edit.setDate(to_qdate(target_date))
            self._to_edit.blockSignals(False)

    def _edit_selected(self) -> None:
        workout = self._selected_workout()
        if workout is None or workout.id is None:
            QMessageBox.information(self, "Редактирование", "Выберите тренировку в списке.")
            return
        exercises = self._repo.list_exercises()
        dialog = WorkoutDialog(exercises=exercises, workout=workout, parent=self)
        if dialog.exec() != WorkoutDialog.DialogCode.Accepted:
            return
        w_date, title, notes, entries = dialog.values()
        self._repo.update_workout(workout.id, w_date, title, notes, entries)
        self._ensure_date_in_filter(w_date)
        self.refresh()
        self.workouts_changed.emit()

    def _delete_selected(self) -> None:
        workout = self._selected_workout()
        if workout is None or workout.id is None:
            QMessageBox.information(self, "Удаление", "Выберите тренировку в списке.")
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
            "Добавить 7 демонстрационных тренировок за последние 14 дней для проверки графиков и статистики?",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self._repo.seed_demo_workouts()
        self._apply_preset_days(30)
        self.workouts_changed.emit()
