"""Диалог добавления и редактирования упражнения в справочнике."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from src.domain.models import MUSCLE_GROUPS, Exercise


class ExerciseDialog(QDialog):
    """Модальное окно создания или изменения упражнения."""

    def __init__(
        self,
        exercise: Exercise | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Редактировать упражнение" if exercise else "Новое упражнение")
        self.setMinimumWidth(380)

        self._name_edit = QLineEdit()
        self._name_edit.setPlaceholderText("Например: Становая тяга")

        self._group_combo = QComboBox()
        self._group_combo.addItems(MUSCLE_GROUPS)

        self._kcal_spin = QDoubleSpinBox()
        self._kcal_spin.setRange(0.5, 50.0)
        self._kcal_spin.setSingleStep(0.5)
        self._kcal_spin.setDecimals(1)
        self._kcal_spin.setSuffix(" ккал/мин")
        self._kcal_spin.setValue(6.0)

        if exercise is not None:
            self._name_edit.setText(exercise.name)
            idx = self._group_combo.findText(exercise.muscle_group)
            if idx >= 0:
                self._group_combo.setCurrentIndex(idx)
            self._kcal_spin.setValue(exercise.kcal_per_min)

        form = QFormLayout()
        form.addRow("Название:", self._name_edit)
        form.addRow("Группа мышц:", self._group_combo)
        form.addRow("Расход калорий:", self._kcal_spin)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("Сохранить")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Отмена")
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def _on_accept(self) -> None:
        if not self._name_edit.text().strip():
            QMessageBox.warning(self, "Ошибка ввода", "Введите название упражнения.")
            return
        self.accept()

    def values(self) -> tuple[str, str, float]:
        """Возвращает введённые поля (название, группа мышц, ккал/мин)."""
        return (
            self._name_edit.text().strip(),
            self._group_combo.currentText(),
            round(float(self._kcal_spin.value()), 2),
        )
