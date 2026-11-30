"""Вкладка настройки целей (похудеть / сохранить / набрать) и расчёта нормы (FR-04)."""

from __future__ import annotations

from datetime import date, timedelta

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from src.domain.calculations import calculate_norm
from src.domain.models import (
    ACTIVITY_LABELS_RU,
    GOAL_LABELS_RU,
    SEX_LABELS_RU,
    ActivityLevel,
    GoalType,
    Sex,
    UserProfile,
)
from src.storage.repository import WorkoutRepository
from .widgets import create_kpi_card


class GoalsTab(QWidget):
    """Экран расчёта дневной нормы калорий и прогресса под выбранную цель."""

    profile_saved = Signal()

    def __init__(self, repo: WorkoutRepository, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._repo = repo
        self._loading = True

        # Левая карточка: параметры и выбор одной из 3 целей
        left_card = QFrame()
        left_card.setObjectName("Card")
        left_layout = QVBoxLayout(left_card)
        left_layout.setContentsMargins(18, 16, 18, 16)
        left_layout.setSpacing(12)

        form_title = QLabel("Параметры пользователя и выбор цели")
        form_title.setObjectName("SectionTitle")
        left_layout.addWidget(form_title)

        self._sex_combo = QComboBox()
        for sex, label in SEX_LABELS_RU.items():
            self._sex_combo.addItem(label, sex)

        self._age_spin = QSpinBox()
        self._age_spin.setRange(12, 100)
        self._age_spin.setSuffix(" лет")

        self._height_spin = QDoubleSpinBox()
        self._height_spin.setRange(100.0, 250.0)
        self._height_spin.setDecimals(1)
        self._height_spin.setSuffix(" см")

        self._weight_spin = QDoubleSpinBox()
        self._weight_spin.setRange(30.0, 300.0)
        self._weight_spin.setDecimals(1)
        self._weight_spin.setSingleStep(0.5)
        self._weight_spin.setSuffix(" кг")

        self._activity_combo = QComboBox()
        for level, label in ACTIVITY_LABELS_RU.items():
            self._activity_combo.addItem(label, level)

        form = QFormLayout()
        form.setSpacing(10)
        form.addRow("Пол:", self._sex_combo)
        form.addRow("Возраст:", self._age_spin)
        form.addRow("Рост:", self._height_spin)
        form.addRow("Текущий вес:", self._weight_spin)
        form.addRow("Активность:", self._activity_combo)
        left_layout.addLayout(form)

        goal_group = QGroupBox("Цель программы")
        goal_layout = QVBoxLayout(goal_group)
        goal_layout.setSpacing(6)
        self._goal_btn_group = QButtonGroup(self)
        self._goal_radios: dict[GoalType, QRadioButton] = {}
        goal_hints = {
            GoalType.LOSE: "Похудеть  (−400 ккал/сут)",
            GoalType.MAINTAIN: "Сохранить  (баланс TDEE)",
            GoalType.GAIN: "Набрать  (+350 ккал/сут)",
        }
        for goal in (GoalType.LOSE, GoalType.MAINTAIN, GoalType.GAIN):
            radio = QRadioButton(goal_hints[goal])
            self._goal_radios[goal] = radio
            self._goal_btn_group.addButton(radio)
            goal_layout.addWidget(radio)
            radio.toggled.connect(self._on_inputs_changed)
        left_layout.addWidget(goal_group)

        save_btn = QPushButton("Сохранить профиль и цель")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self._save_profile)

        self._save_status = QLabel("")
        self._save_status.setStyleSheet("color: #059669; font-weight: 600;")

        left_layout.addWidget(save_btn)
        left_layout.addWidget(self._save_status)
        left_layout.addStretch()

        # Правая карточка: расчёт нормы и недельный прогресс по тренировкам
        right_card = QFrame()
        right_card.setObjectName("Card")
        right_layout = QVBoxLayout(right_card)
        right_layout.setContentsMargins(18, 16, 18, 16)
        right_layout.setSpacing(14)

        result_title = QLabel("Расчёт суточной нормы и ориентира тренировок")
        result_title.setObjectName("SectionTitle")
        right_layout.addWidget(result_title)

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(10)
        c_bmr, self._bmr_val = create_kpi_card("Базовый обмен (BMR)", accent="Blue")
        c_tdee, self._tdee_val = create_kpi_card("Поддержание (TDEE)", accent="Purple")
        c_target, self._target_val = create_kpi_card("Целевая норма питания", accent="Green")
        for c in (c_bmr, c_tdee, c_target):
            kpi_row.addWidget(c)
        right_layout.addLayout(kpi_row)

        self._delta_label = QLabel()
        self._delta_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #1D4ED8;")
        self._desc_label = QLabel()
        self._desc_label.setWordWrap(True)
        self._desc_label.setStyleSheet("color: #334155;")

        right_layout.addWidget(self._delta_label)
        right_layout.addWidget(self._desc_label)

        progress_box = QGroupBox("Фактический расход на тренировки за последние 7 дней")
        progress_layout = QVBoxLayout(progress_box)
        progress_layout.setSpacing(8)
        self._weekly_label = QLabel()
        self._weekly_bar = QProgressBar()
        self._weekly_bar.setRange(0, 100)
        progress_layout.addWidget(self._weekly_label)
        progress_layout.addWidget(self._weekly_bar)
        right_layout.addWidget(progress_box)

        formula_note = QLabel(
            "Методика расчёта: BMR по формуле Миффлина — Сан-Жеора, TDEE = BMR × коэффициент активности. "
            "Для цели «Похудеть» применяется дефицит −400 ккал/сут, «Сохранить» — 0 ккал, "
            "«Набрать» — профицит +350 ккал/сут."
        )
        formula_note.setWordWrap(True)
        formula_note.setObjectName("MutedLabel")
        right_layout.addWidget(formula_note)
        right_layout.addStretch()

        root = QHBoxLayout(self)
        root.setContentsMargins(6, 6, 6, 6)
        root.setSpacing(12)
        root.addWidget(left_card, stretch=2)
        root.addWidget(right_card, stretch=3)

        for widget in (self._sex_combo, self._activity_combo):
            widget.currentIndexChanged.connect(self._on_inputs_changed)
        for spin in (self._age_spin, self._height_spin, self._weight_spin):
            spin.valueChanged.connect(self._on_inputs_changed)

        self.refresh()

    def refresh(self) -> None:
        """Загружает сохранённый профиль из БД и пересчитывает показатели."""
        self._loading = True
        profile = self._repo.get_profile()

        self._set_combo_by_data(self._sex_combo, profile.sex)
        self._age_spin.setValue(profile.age)
        self._height_spin.setValue(profile.height_cm)
        self._weight_spin.setValue(profile.weight_kg)
        self._set_combo_by_data(self._activity_combo, profile.activity_level)
        self._goal_radios[profile.goal].setChecked(True)

        self._loading = False
        self._recalculate_preview()

    def refresh_progress_only(self) -> None:
        """Обновляет расчёт нормы и прогресс по журналу без сброса полей формы."""
        self._recalculate_preview()

    @staticmethod
    def _set_combo_by_data(combo: QComboBox, target: object) -> None:
        for idx in range(combo.count()):
            if combo.itemData(idx) == target:
                combo.setCurrentIndex(idx)
                return

    def _current_goal(self) -> GoalType:
        for goal, radio in self._goal_radios.items():
            if radio.isChecked():
                return goal
        return GoalType.MAINTAIN

    def _collect_profile(self) -> UserProfile:
        sex = self._sex_combo.currentData()
        activity = self._activity_combo.currentData()
        return UserProfile(
            sex=sex if isinstance(sex, Sex) else Sex.MALE,
            age=self._age_spin.value(),
            height_cm=self._height_spin.value(),
            weight_kg=self._weight_spin.value(),
            activity_level=activity if isinstance(activity, ActivityLevel) else ActivityLevel.MODERATE,
            goal=self._current_goal(),
        )

    def _on_inputs_changed(self) -> None:
        if self._loading:
            return
        self._save_status.setText("Параметры изменены — нажмите «Сохранить профиль и цель»")
        self._save_status.setStyleSheet("color: #D97706; font-weight: 600;")
        self._recalculate_preview()

    def _save_profile(self) -> None:
        profile = self._collect_profile()
        self._repo.save_profile(profile)
        self._save_status.setText("Профиль и цель сохранены в базе данных")
        self._save_status.setStyleSheet("color: #059669; font-weight: 600;")
        self._recalculate_preview()
        self.profile_saved.emit()

    def _recalculate_preview(self) -> None:
        profile = self._collect_profile()
        norm = calculate_norm(profile)

        self._bmr_val.setText(f"{norm.bmr_kcal:.0f} ккал")
        self._tdee_val.setText(f"{norm.tdee_kcal:.0f} ккал")
        self._target_val.setText(f"{norm.target_intake_kcal:.0f} ккал")

        sign = "+" if norm.calorie_delta_kcal > 0 else ""
        self._delta_label.setText(
            f"Выбранная цель: «{GOAL_LABELS_RU[norm.goal]}» ({sign}{norm.calorie_delta_kcal:.0f} ккал от TDEE)"
        )
        self._desc_label.setText(norm.goal_description)

        today = date.today()
        week_workouts = self._repo.list_workouts(
            start_date=today - timedelta(days=6),
            end_date=today,
        )
        burned_7d = sum(w.total_calories for w in week_workouts)
        target_7d = norm.weekly_workout_target_kcal
        pct = min(100, int(round((burned_7d / target_7d) * 100))) if target_7d > 0 else 0

        self._weekly_label.setText(
            f"Выполнено за 7 дней: {burned_7d:.1f} из {target_7d:.0f} ккал ({pct}% от ориентира)"
        )
        self._weekly_bar.setValue(pct)
        self._weekly_bar.setFormat(f"{pct}%")
