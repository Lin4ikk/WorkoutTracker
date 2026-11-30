"""Карточка отдельной тренировки с кнопкой отметки «Выполнена» в один клик."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.domain.models import Workout


class WorkoutCard(QFrame):
    """Интерактивная карточка тренировки с составом подходов и кнопкой выполнения."""

    toggle_completed = Signal(int, bool)  # workout_id, new_state
    edit_requested = Signal(int)
    delete_requested = Signal(int)

    def __init__(self, workout: Workout, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._workout = workout
        wid = workout.id or 0
        self.setObjectName("WorkoutCardDone" if workout.is_completed else "WorkoutCardPlanned")

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)

        # Верхняя строка: дата, название, бейдж статуса, кнопки
        top_row = QHBoxLayout()
        top_row.setSpacing(8)

        date_lbl = QLabel(workout.workout_date.strftime("%d.%m.%Y"))
        date_lbl.setStyleSheet(
            "background-color: #F1F5F9; color: #334155; border-radius: 6px; "
            "padding: 3px 8px; font-size: 12px; font-weight: 700;"
        )

        title_lbl = QLabel(workout.title)
        title_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #0F172A;")

        status_lbl = QLabel("Выполнена" if workout.is_completed else "Запланирована")
        status_lbl.setObjectName("StatusDoneBadge" if workout.is_completed else "StatusPlannedBadge")

        self.complete_btn = QPushButton(
            "✓ Выполнена" if workout.is_completed else "Отметить выполненной"
        )
        self.complete_btn.setObjectName(
            "CompleteToggleDone" if workout.is_completed else "CompleteTogglePlanned"
        )
        self.complete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.complete_btn.setToolTip(
            "Нажмите, чтобы снять отметку выполнения"
            if workout.is_completed
            else "Нажмите, чтобы отметить тренировку выполненной"
        )
        self.complete_btn.clicked.connect(
            lambda: self.toggle_completed.emit(wid, not workout.is_completed)
        )

        edit_btn = QPushButton("Изменить")
        edit_btn.setObjectName("PillButton")
        edit_btn.clicked.connect(lambda: self.edit_requested.emit(wid))

        del_btn = QPushButton("Удалить")
        del_btn.setObjectName("DangerButton")
        del_btn.clicked.connect(lambda: self.delete_requested.emit(wid))

        top_row.addWidget(date_lbl)
        top_row.addWidget(title_lbl)
        top_row.addWidget(status_lbl)
        top_row.addStretch()
        top_row.addWidget(self.complete_btn)
        top_row.addWidget(edit_btn)
        top_row.addWidget(del_btn)
        root.addLayout(top_row)

        # Строка сводных показателей
        metrics_row = QHBoxLayout()
        metrics_row.setSpacing(8)
        for text in (
            f"{workout.total_calories:.1f} ккал",
            f"{workout.total_duration_min:.1f} мин",
            f"{workout.total_sets} подходов",
            f"{len(workout.entries)} упр.",
        ):
            pill = QLabel(text)
            pill.setObjectName("MetricPill")
            metrics_row.addWidget(pill)
        metrics_row.addStretch()
        root.addLayout(metrics_row)

        if workout.notes:
            notes_lbl = QLabel(f"Заметка: {workout.notes}")
            notes_lbl.setObjectName("MutedLabel")
            notes_lbl.setWordWrap(True)
            root.addWidget(notes_lbl)

        # Компактный список упражнений внутри карточки
        entries_box = QFrame()
        entries_box.setStyleSheet(
            "background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px;"
        )
        entries_layout = QVBoxLayout(entries_box)
        entries_layout.setContentsMargins(12, 8, 12, 8)
        entries_layout.setSpacing(6)

        for idx, entry in enumerate(workout.entries):
            if idx > 0:
                sep = QFrame()
                sep.setFrameShape(QFrame.Shape.HLine)
                sep.setStyleSheet("background-color: #E2E8F0; max-height: 1px; border: none;")
                entries_layout.addWidget(sep)

            erow = QHBoxLayout()
            erow.setSpacing(10)

            name_lbl = QLabel(entry.exercise_name)
            name_lbl.setStyleSheet("font-weight: 600; color: #0F172A; border: none;")

            grp_lbl = QLabel(entry.muscle_group)
            grp_lbl.setStyleSheet(
                "background-color: #E2E8F0; color: #334155; border-radius: 6px; "
                "padding: 2px 8px; font-size: 11px; font-weight: 600; border: none;"
            )

            weight_part = f" • {entry.weight_kg:.1f} кг" if entry.weight_kg > 0 else ""
            reps_part = f" × {entry.reps}" if entry.reps > 0 else ""
            detail_lbl = QLabel(
                f"{entry.sets_count} подх.{reps_part}{weight_part} • {entry.duration_min:.1f} мин"
            )
            detail_lbl.setStyleSheet("color: #475569; font-size: 12px; border: none;")

            kcal_lbl = QLabel(f"{entry.calories_burned:.1f} ккал")
            kcal_lbl.setStyleSheet("color: #059669; font-weight: 700; font-size: 12px; border: none;")

            erow.addWidget(name_lbl, stretch=2)
            erow.addWidget(grp_lbl)
            erow.addWidget(detail_lbl)
            erow.addStretch()
            erow.addWidget(kcal_lbl)
            entries_layout.addLayout(erow)

        root.addWidget(entries_box)
