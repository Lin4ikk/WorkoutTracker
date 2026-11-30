"""Диалог создания и редактирования тренировки с подходами и статусом выполнения."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.domain.calculations import calculate_entry_calories
from src.domain.models import MUSCLE_GROUPS, Exercise, Workout, WorkoutEntry
from .widgets import MuscleBadgeDelegate, from_qdate, style_table, to_qdate


class WorkoutDialog(QDialog):
    """Удобное окно создания или редактирования тренировки с быстрыми шаблонами."""

    def __init__(
        self,
        exercises: list[Exercise],
        workout: Workout | None = None,
        *,
        default_date: date | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._all_exercises = exercises
        self._filtered_exercises = list(exercises)
        self._entries: list[WorkoutEntry] = list(workout.entries) if workout else []

        self.setWindowTitle("Редактировать тренировку" if workout else "Новая тренировка")
        self.setMinimumSize(820, 620)

        target_date = workout.workout_date if workout else (default_date or date.today())
        initial_completed = workout.is_completed if workout else (target_date <= date.today())

        # Блок 1: дата, статус, название, быстрые шаблоны
        top_card = QFrame()
        top_card.setObjectName("Card")
        top_layout = QVBoxLayout(top_card)
        top_layout.setContentsMargins(16, 14, 16, 14)
        top_layout.setSpacing(10)

        meta_grid = QGridLayout()
        meta_grid.setHorizontalSpacing(12)
        meta_grid.setVerticalSpacing(6)

        self._date_edit = QDateEdit()
        self._date_edit.setCalendarPopup(True)
        self._date_edit.setDisplayFormat("dd.MM.yyyy")
        self._date_edit.setDate(to_qdate(target_date))

        self._title_edit = QLineEdit(workout.title if workout else "Силовая тренировка")
        self._title_edit.setPlaceholderText("Например: Грудь и плечи")

        self._completed_check = QCheckBox("Тренировка выполнена")
        self._completed_check.setChecked(initial_completed)

        self._notes_edit = QLineEdit(workout.notes if workout else "")
        self._notes_edit.setPlaceholderText("Необязательная заметка: самочувствие, рабочий темп...")

        meta_grid.addWidget(QLabel("Дата:"), 0, 0)
        meta_grid.addWidget(QLabel("Название тренировки:"), 0, 1)
        meta_grid.addWidget(QLabel("Статус:"), 0, 2)
        meta_grid.addWidget(self._date_edit, 1, 0)
        meta_grid.addWidget(self._title_edit, 1, 1)
        meta_grid.addWidget(self._completed_check, 1, 2)
        meta_grid.setColumnStretch(1, 2)
        top_layout.addLayout(meta_grid)

        # Быстрые кнопки шаблонов названия
        presets_row = QHBoxLayout()
        presets_row.setSpacing(6)
        presets_lbl = QLabel("Быстрое название:")
        presets_lbl.setObjectName("MutedLabel")
        presets_row.addWidget(presets_lbl)
        for preset in ("Силовая", "Грудь и трицепс", "Спина и бицепс", "Ноги и плечи", "Кардио и пресс"):
            btn = QPushButton(preset)
            btn.setObjectName("PillButton")
            btn.clicked.connect(lambda _c=False, t=preset: self._title_edit.setText(t))
            presets_row.addWidget(btn)
        presets_row.addStretch()
        top_layout.addLayout(presets_row)

        notes_row = QHBoxLayout()
        notes_lbl = QLabel("Заметка:")
        notes_lbl.setObjectName("MutedLabel")
        notes_row.addWidget(notes_lbl)
        notes_row.addWidget(self._notes_edit, stretch=1)
        top_layout.addLayout(notes_row)

        # Блок 2: конструктор добавления упражнения и подходов
        builder_box = QFrame()
        builder_box.setObjectName("Card")
        builder_layout = QVBoxLayout(builder_box)
        builder_layout.setContentsMargins(16, 14, 16, 14)
        builder_layout.setSpacing(10)

        builder_title = QLabel("Добавить упражнение и подходы")
        builder_title.setObjectName("SectionTitle")
        builder_layout.addWidget(builder_title)

        picker_grid = QGridLayout()
        picker_grid.setHorizontalSpacing(10)
        picker_grid.setVerticalSpacing(5)

        self._group_filter = QComboBox()
        self._group_filter.addItem("Все группы")
        self._group_filter.addItems(MUSCLE_GROUPS)
        self._group_filter.currentTextChanged.connect(self._reload_exercise_combo)

        self._ex_combo = QComboBox()
        self._ex_combo.currentIndexChanged.connect(self._update_entry_preview)

        self._sets_spin = QSpinBox()
        self._sets_spin.setRange(1, 50)
        self._sets_spin.setValue(3)

        self._reps_spin = QSpinBox()
        self._reps_spin.setRange(0, 500)
        self._reps_spin.setValue(12)

        self._weight_spin = QDoubleSpinBox()
        self._weight_spin.setRange(0.0, 500.0)
        self._weight_spin.setSingleStep(2.5)
        self._weight_spin.setDecimals(1)
        self._weight_spin.setSuffix(" кг")

        self._duration_spin = QDoubleSpinBox()
        self._duration_spin.setRange(1.0, 360.0)
        self._duration_spin.setSingleStep(1.0)
        self._duration_spin.setDecimals(1)
        self._duration_spin.setValue(15.0)
        self._duration_spin.setSuffix(" мин")
        self._duration_spin.valueChanged.connect(self._update_entry_preview)

        picker_grid.addWidget(QLabel("Группа мышц:"), 0, 0)
        picker_grid.addWidget(QLabel("Упражнение:"), 0, 1)
        picker_grid.addWidget(QLabel("Подходы:"), 0, 2)
        picker_grid.addWidget(QLabel("Повт.:"), 0, 3)
        picker_grid.addWidget(QLabel("Вес:"), 0, 4)
        picker_grid.addWidget(QLabel("Время:"), 0, 5)

        picker_grid.addWidget(self._group_filter, 1, 0)
        picker_grid.addWidget(self._ex_combo, 1, 1)
        picker_grid.addWidget(self._sets_spin, 1, 2)
        picker_grid.addWidget(self._reps_spin, 1, 3)
        picker_grid.addWidget(self._weight_spin, 1, 4)
        picker_grid.addWidget(self._duration_spin, 1, 5)
        picker_grid.setColumnStretch(1, 3)
        builder_layout.addLayout(picker_grid)

        row2 = QHBoxLayout()
        self._preview_label = QLabel("Расчёт расхода: 0.0 ккал")
        self._preview_label.setStyleSheet("color: #059669; font-weight: 700;")

        self._add_btn = QPushButton("+ Добавить в тренировку")
        self._add_btn.setObjectName("SuccessButton")
        self._add_btn.clicked.connect(self._add_entry)

        row2.addWidget(self._preview_label)
        row2.addStretch()
        row2.addWidget(self._add_btn)
        builder_layout.addLayout(row2)

        # Блок 3: таблица добавленных упражнений
        self._table = QTableWidget(0, 7)
        self._table.setHorizontalHeaderLabels(
            ["Упражнение", "Группа мышц", "Подходы", "Повт.", "Вес (кг)", "Минуты", "Ккал"]
        )
        style_table(self._table)
        self._table.setItemDelegateForColumn(1, MuscleBadgeDelegate(self._table))
        d_header = self._table.horizontalHeader()
        d_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in range(1, 7):
            d_header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)

        table_actions = QHBoxLayout()
        self._summary_label = QLabel()
        self._summary_label.setStyleSheet("font-weight: 700; font-size: 14px; color: #0F172A;")

        remove_btn = QPushButton("Удалить выбранную строку")
        remove_btn.setObjectName("DangerButton")
        remove_btn.clicked.connect(self._remove_selected_entry)

        table_actions.addWidget(self._summary_label)
        table_actions.addStretch()
        table_actions.addWidget(remove_btn)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("Сохранить тренировку")
        buttons.button(QDialogButtonBox.StandardButton.Save).setObjectName("PrimaryButton")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Отмена")
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.addWidget(top_card)
        layout.addWidget(builder_box)
        layout.addWidget(self._table, stretch=1)
        layout.addLayout(table_actions)
        layout.addWidget(buttons)

        self._reload_exercise_combo()
        self._refresh_table()

    def _reload_exercise_combo(self) -> None:
        selected_group = self._group_filter.currentText()
        if selected_group == "Все группы":
            self._filtered_exercises = list(self._all_exercises)
        else:
            self._filtered_exercises = [
                ex for ex in self._all_exercises if ex.muscle_group == selected_group
            ]

        self._ex_combo.blockSignals(True)
        self._ex_combo.clear()
        for ex in self._filtered_exercises:
            self._ex_combo.addItem(f"{ex.name} ({ex.kcal_per_min:.1f} ккал/мин)", ex)
        self._ex_combo.blockSignals(False)
        self._add_btn.setEnabled(bool(self._filtered_exercises))
        self._update_entry_preview()

    def _update_entry_preview(self) -> None:
        ex = self._ex_combo.currentData()
        if not isinstance(ex, Exercise):
            self._preview_label.setText("Нет упражнений в выбранной группе.")
            return
        kcal = calculate_entry_calories(self._duration_spin.value(), ex.kcal_per_min)
        self._preview_label.setText(
            f"Расчёт: {self._duration_spin.value():.1f} мин × "
            f"{ex.kcal_per_min:.1f} ккал/мин = {kcal:.1f} ккал"
        )

    def _add_entry(self) -> None:
        ex = self._ex_combo.currentData()
        if not isinstance(ex, Exercise):
            return
        entry = WorkoutEntry(
            id=None,
            workout_id=None,
            exercise_id=ex.id,
            exercise_name=ex.name,
            muscle_group=ex.muscle_group,
            kcal_per_min=ex.kcal_per_min,
            sets_count=self._sets_spin.value(),
            reps=self._reps_spin.value(),
            weight_kg=self._weight_spin.value(),
            duration_min=self._duration_spin.value(),
        )
        self._entries.append(entry)
        self._refresh_table()

    def _remove_selected_entry(self) -> None:
        row = self._table.currentRow()
        if row < 0 or row >= len(self._entries):
            QMessageBox.information(self, "Удаление строки", "Выберите строку в таблице.")
            return
        del self._entries[row]
        self._refresh_table()

    def _refresh_table(self) -> None:
        self._table.setRowCount(len(self._entries))
        total_sets = 0
        total_min = 0.0
        total_kcal = 0.0

        for idx, entry in enumerate(self._entries):
            total_sets += entry.sets_count
            total_min += entry.duration_min
            total_kcal += entry.calories_burned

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
                self._table.setItem(idx, col, item)

        self._summary_label.setText(
            f"Итого: {len(self._entries)} упр. • {total_sets} подх. • "
            f"{total_min:.1f} мин • {total_kcal:.1f} ккал"
        )

    def _on_accept(self) -> None:
        if not self._title_edit.text().strip():
            QMessageBox.warning(self, "Ошибка ввода", "Введите название тренировки.")
            return
        if not self._entries:
            QMessageBox.warning(
                self,
                "Пустая тренировка",
                "Добавьте в тренировку хотя бы одно упражнение с подходами.",
            )
            return
        self.accept()

    def values(self) -> tuple[date, str, str, list[WorkoutEntry], bool]:
        """Возвращает дату, название, заметку, подходы и отметку выполнения."""
        return (
            from_qdate(self._date_edit.date()),
            self._title_edit.text().strip(),
            self._notes_edit.text().strip(),
            list(self._entries),
            self._completed_check.isChecked(),
        )
