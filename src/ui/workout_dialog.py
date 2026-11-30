"""Диалог создания и редактирования тренировки с подходами."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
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
from src.domain.models import Exercise, Workout, WorkoutEntry
from .widgets import MuscleBadgeDelegate, style_table


class WorkoutDialog(QDialog):
    """Окно создания или редактирования тренировки с добавлением подходов."""

    def __init__(
        self,
        exercises: list[Exercise],
        workout: Workout | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._exercises = exercises
        self._entries: list[WorkoutEntry] = list(workout.entries) if workout else []

        self.setWindowTitle("Редактировать тренировку" if workout else "Новая тренировка")
        self.setMinimumSize(780, 560)

        self._date_edit = QDateEdit()
        self._date_edit.setCalendarPopup(True)
        self._date_edit.setDisplayFormat("dd.MM.yyyy")
        target_date = workout.workout_date if workout else date.today()
        self._date_edit.setDate(QDate(target_date.year, target_date.month, target_date.day))

        self._title_edit = QLineEdit(workout.title if workout else "Силовая тренировка")
        self._title_edit.setPlaceholderText("Например: Грудь и плечи")

        self._notes_edit = QLineEdit(workout.notes if workout else "")
        self._notes_edit.setPlaceholderText("Необязательная заметка о самочувствии или темпе")

        header_form = QFormLayout()
        header_form.addRow("Дата тренировки:", self._date_edit)
        header_form.addRow("Название:", self._title_edit)
        header_form.addRow("Заметка:", self._notes_edit)

        # Панель добавления подхода / упражнения
        builder_box = QFrame()
        builder_box.setObjectName("Card")
        builder_layout = QVBoxLayout(builder_box)

        builder_title = QLabel("Добавить упражнение и подходы")
        builder_title.setObjectName("SectionTitle")
        builder_layout.addWidget(builder_title)

        row1 = QHBoxLayout()
        self._ex_combo = QComboBox()
        for ex in self._exercises:
            self._ex_combo.addItem(
                f"{ex.name} ({ex.muscle_group} • {ex.kcal_per_min:.1f} ккал/мин)",
                ex,
            )
        self._ex_combo.currentIndexChanged.connect(self._update_entry_preview)

        self._sets_spin = QSpinBox()
        self._sets_spin.setRange(1, 50)
        self._sets_spin.setValue(3)
        self._sets_spin.setPrefix("Подх: ")

        self._reps_spin = QSpinBox()
        self._reps_spin.setRange(0, 500)
        self._reps_spin.setValue(12)
        self._reps_spin.setPrefix("Повт: ")

        self._weight_spin = QDoubleSpinBox()
        self._weight_spin.setRange(0.0, 500.0)
        self._weight_spin.setSingleStep(2.5)
        self._weight_spin.setDecimals(1)
        self._weight_spin.setPrefix("Вес: ")
        self._weight_spin.setSuffix(" кг")

        self._duration_spin = QDoubleSpinBox()
        self._duration_spin.setRange(1.0, 360.0)
        self._duration_spin.setSingleStep(1.0)
        self._duration_spin.setDecimals(1)
        self._duration_spin.setValue(15.0)
        self._duration_spin.setPrefix("Время: ")
        self._duration_spin.setSuffix(" мин")
        self._duration_spin.valueChanged.connect(self._update_entry_preview)

        row1.addWidget(self._ex_combo, stretch=3)
        row1.addWidget(self._sets_spin, stretch=1)
        row1.addWidget(self._reps_spin, stretch=1)
        row1.addWidget(self._weight_spin, stretch=1)
        row1.addWidget(self._duration_spin, stretch=1)
        builder_layout.addLayout(row1)

        row2 = QHBoxLayout()
        self._preview_label = QLabel("Расчёт расхода: 0.0 ккал")
        self._preview_label.setStyleSheet("color: #059669; font-weight: 600;")

        add_btn = QPushButton("+ Добавить упражнение")
        add_btn.setObjectName("SuccessButton")
        add_btn.setEnabled(bool(self._exercises))
        add_btn.clicked.connect(self._add_entry)

        row2.addWidget(self._preview_label)
        row2.addStretch()
        row2.addWidget(add_btn)
        builder_layout.addLayout(row2)

        # Таблица добавленных упражнений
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
        self._summary_label.setStyleSheet("font-weight: 700; color: #1E293B;")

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
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Отмена")
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(header_form)
        layout.addWidget(builder_box)
        layout.addWidget(self._table, stretch=1)
        layout.addLayout(table_actions)
        layout.addWidget(buttons)

        self._update_entry_preview()
        self._refresh_table()

    def _update_entry_preview(self) -> None:
        ex = self._ex_combo.currentData()
        if not isinstance(ex, Exercise):
            self._preview_label.setText("Добавьте хотя бы одно упражнение в справочник.")
            return
        kcal = calculate_entry_calories(self._duration_spin.value(), ex.kcal_per_min)
        self._preview_label.setText(
            f"Расчёт расхода: {self._duration_spin.value():.1f} мин × "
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

    def values(self) -> tuple[date, str, str, list[WorkoutEntry]]:
        """Возвращает дату, название, заметку и список подходов."""
        qdate = self._date_edit.date()
        w_date = date(qdate.year(), qdate.month(), qdate.day())
        return (
            w_date,
            self._title_edit.text().strip(),
            self._notes_edit.text().strip(),
            list(self._entries),
        )
