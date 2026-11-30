"""Вкладка управления справочником упражнений (FR-01, FR-07)."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.domain.models import MUSCLE_GROUPS, Exercise
from src.storage.repository import WorkoutRepository
from .exercise_dialog import ExerciseDialog


class ExercisesTab(QWidget):
    """Экран просмотра, поиска и CRUD-управления справочником упражнений."""

    exercises_changed = Signal()

    def __init__(self, repo: WorkoutRepository, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._repo = repo
        self._items: list[Exercise] = []

        self._search_edit = QLineEdit()
        self._search_edit.setPlaceholderText("Поиск по названию упражнения...")
        self._search_edit.textChanged.connect(self.refresh)

        self._group_filter = QComboBox()
        self._group_filter.addItem("Все")
        self._group_filter.addItems(MUSCLE_GROUPS)
        self._group_filter.currentTextChanged.connect(self.refresh)

        add_btn = QPushButton("+ Добавить упражнение")
        add_btn.setObjectName("PrimaryButton")
        add_btn.clicked.connect(self._add_exercise)

        edit_btn = QPushButton("Редактировать")
        edit_btn.clicked.connect(self._edit_selected)

        delete_btn = QPushButton("Удалить")
        delete_btn.setObjectName("DangerButton")
        delete_btn.clicked.connect(self._delete_selected)

        toolbar = QHBoxLayout()
        toolbar.addWidget(QLabel("Поиск:"))
        toolbar.addWidget(self._search_edit, stretch=2)
        toolbar.addWidget(QLabel("Группа мышц:"))
        toolbar.addWidget(self._group_filter, stretch=1)
        toolbar.addStretch()
        toolbar.addWidget(add_btn)
        toolbar.addWidget(edit_btn)
        toolbar.addWidget(delete_btn)

        self._table = QTableWidget(0, 3)
        self._table.setHorizontalHeaderLabels(["Название упражнения", "Группа мышц", "Расход (ккал/мин)"])
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setAlternatingRowColors(True)
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self._table.itemDoubleClicked.connect(lambda _item: self._edit_selected())

        self._count_label = QLabel()
        self._count_label.setStyleSheet("color: #64748B;")

        layout = QVBoxLayout(self)
        layout.addLayout(toolbar)
        layout.addWidget(self._table, stretch=1)
        layout.addWidget(self._count_label)

        self.refresh()

    def refresh(self) -> None:
        """Перечитывает справочник с учётом поиска и фильтра."""
        self._items = self._repo.list_exercises(
            search=self._search_edit.text(),
            muscle_group=self._group_filter.currentText(),
        )
        self._table.setRowCount(len(self._items))
        for row, ex in enumerate(self._items):
            name_item = QTableWidgetItem(ex.name)
            group_item = QTableWidgetItem(ex.muscle_group)
            kcal_item = QTableWidgetItem(f"{ex.kcal_per_min:.1f}")
            group_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            kcal_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            self._table.setItem(row, 0, name_item)
            self._table.setItem(row, 1, group_item)
            self._table.setItem(row, 2, kcal_item)

        self._count_label.setText(f"Показано упражнений: {len(self._items)}")

    def _selected_exercise(self) -> Exercise | None:
        row = self._table.currentRow()
        if 0 <= row < len(self._items):
            return self._items[row]
        return None

    def _add_exercise(self) -> None:
        dialog = ExerciseDialog(parent=self)
        if dialog.exec() != ExerciseDialog.DialogCode.Accepted:
            return
        name, group, kcal = dialog.values()
        try:
            self._repo.create_exercise(name=name, muscle_group=group, kcal_per_min=kcal)
        except ValueError as exc:
            QMessageBox.warning(self, "Не удалось добавить", str(exc))
            return
        self.refresh()
        self.exercises_changed.emit()

    def _edit_selected(self) -> None:
        ex = self._selected_exercise()
        if ex is None or ex.id is None:
            QMessageBox.information(self, "Редактирование", "Выберите упражнение в таблице.")
            return
        dialog = ExerciseDialog(exercise=ex, parent=self)
        if dialog.exec() != ExerciseDialog.DialogCode.Accepted:
            return
        name, group, kcal = dialog.values()
        try:
            self._repo.update_exercise(ex.id, name=name, muscle_group=group, kcal_per_min=kcal)
        except (ValueError, KeyError) as exc:
            QMessageBox.warning(self, "Не удалось обновить", str(exc))
            return
        self.refresh()
        self.exercises_changed.emit()

    def _delete_selected(self) -> None:
        ex = self._selected_exercise()
        if ex is None or ex.id is None:
            QMessageBox.information(self, "Удаление", "Выберите упражнение в таблице.")
            return
        answer = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Удалить упражнение «{ex.name}» из справочника?\n"
            "Уже записанные прошлые тренировки в журнале сохранятся.",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self._repo.delete_exercise(ex.id)
        self.refresh()
        self.exercises_changed.emit()
