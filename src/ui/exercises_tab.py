"""Вкладка управления справочником упражнений (FR-01, FR-07)."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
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
from .widgets import MuscleBadgeDelegate, style_table


class ExercisesTab(QWidget):
    """Экран просмотра, поиска и CRUD-управления справочником упражнений."""

    exercises_changed = Signal()

    def __init__(self, repo: WorkoutRepository, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._repo = repo
        self._items: list[Exercise] = []

        # Заголовок страницы + кнопки CRUD
        header_row = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        page_title = QLabel("Справочник упражнений")
        page_title.setObjectName("PageTitle")
        page_sub = QLabel("База упражнений с группами мышц и интенсивностью расхода калорий")
        page_sub.setObjectName("PageSubtitle")
        title_box.addWidget(page_title)
        title_box.addWidget(page_sub)

        add_btn = QPushButton("+ Добавить упражнение")
        add_btn.setObjectName("PrimaryButton")
        add_btn.clicked.connect(self._add_exercise)

        edit_btn = QPushButton("Редактировать")
        edit_btn.clicked.connect(self._edit_selected)

        delete_btn = QPushButton("Удалить")
        delete_btn.setObjectName("DangerButton")
        delete_btn.clicked.connect(self._delete_selected)

        header_row.addLayout(title_box)
        header_row.addStretch()
        header_row.addWidget(edit_btn)
        header_row.addWidget(delete_btn)
        header_row.addWidget(add_btn)

        # Карточка поиска и фильтрации
        filter_card = QFrame()
        filter_card.setObjectName("ToolbarCard")
        toolbar = QHBoxLayout(filter_card)
        toolbar.setContentsMargins(14, 10, 14, 10)
        toolbar.setSpacing(10)

        self._search_edit = QLineEdit()
        self._search_edit.setPlaceholderText("Поиск по названию упражнения (например: жим)...")
        self._search_edit.textChanged.connect(self.refresh)

        self._group_filter = QComboBox()
        self._group_filter.addItem("Все")
        self._group_filter.addItems(MUSCLE_GROUPS)
        self._group_filter.currentTextChanged.connect(self.refresh)

        self._count_label = QLabel()
        self._count_label.setObjectName("MutedLabel")

        toolbar.addWidget(QLabel("Поиск:"))
        toolbar.addWidget(self._search_edit, stretch=2)
        toolbar.addWidget(QLabel("Группа мышц:"))
        toolbar.addWidget(self._group_filter, stretch=1)
        toolbar.addSpacing(8)
        toolbar.addWidget(self._count_label)

        self._table = QTableWidget(0, 3)
        self._table.setHorizontalHeaderLabels(["Название упражнения", "Группа мышц", "Расход (ккал/мин)"])
        style_table(self._table)
        self._table.setItemDelegateForColumn(1, MuscleBadgeDelegate(self._table))
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self._table.itemDoubleClicked.connect(lambda _item: self._edit_selected())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        layout.addLayout(header_row)
        layout.addWidget(filter_card)
        layout.addWidget(self._table, stretch=1)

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
            kcal_item = QTableWidgetItem(f"{ex.kcal_per_min:.1f} ккал/мин")
            group_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            kcal_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            self._table.setItem(row, 0, name_item)
            self._table.setItem(row, 1, group_item)
            self._table.setItem(row, 2, kcal_item)

        self._count_label.setText(f"Найдено: {len(self._items)}")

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
