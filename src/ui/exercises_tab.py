"""Раздел управления справочником упражнений с быстрыми фильтрами-пилюлями (FR-01, FR-07)."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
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
    """Экран просмотра, быстрого поиска и CRUD-управления справочником упражнений."""

    exercises_changed = Signal()

    def __init__(self, repo: WorkoutRepository, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._repo = repo
        self._items: list[Exercise] = []
        self._selected_group: str = "Все"

        header_row = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        page_title = QLabel("Справочник упражнений")
        page_title.setObjectName("PageTitle")
        page_sub = QLabel("Нажмите на группу мышц для быстрой фильтрации или добавьте своё упражнение")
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

        # Поиск + быстрые кнопки-фильтры по группам мышц
        filter_card = QFrame()
        filter_card.setObjectName("ToolbarCard")
        filter_v = QVBoxLayout(filter_card)
        filter_v.setContentsMargins(14, 12, 14, 12)
        filter_v.setSpacing(10)

        search_row = QHBoxLayout()
        self._search_edit = QLineEdit()
        self._search_edit.setPlaceholderText("Поиск по названию упражнения (например: жим)...")
        self._search_edit.textChanged.connect(self.refresh)
        self._count_label = QLabel()
        self._count_label.setObjectName("MutedLabel")
        search_row.addWidget(self._search_edit, stretch=1)
        search_row.addSpacing(10)
        search_row.addWidget(self._count_label)
        filter_v.addLayout(search_row)

        pills_row = QHBoxLayout()
        pills_row.setSpacing(6)
        self._group_btns = QButtonGroup(self)
        self._group_btns.setExclusive(True)
        for grp in ("Все", *MUSCLE_GROUPS):
            pill = QPushButton(grp)
            pill.setObjectName("PillButton")
            pill.setCheckable(True)
            pill.setChecked(grp == "Все")
            pill.clicked.connect(lambda _c=False, g=grp: self._set_group_filter(g))
            self._group_btns.addButton(pill)
            pills_row.addWidget(pill)
        pills_row.addStretch()
        filter_v.addLayout(pills_row)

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

    def _set_group_filter(self, group: str) -> None:
        self._selected_group = group
        self.refresh()

    def refresh(self) -> None:
        """Перечитывает справочник с учётом поиска и выбранной группы мышц."""
        self._items = self._repo.list_exercises(
            search=self._search_edit.text(),
            muscle_group=self._selected_group,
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

        self._count_label.setText(f"Показано: {len(self._items)}")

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
