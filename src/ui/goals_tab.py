"""Вкладка настройки целей (похудеть / сохранить / набрать) и расчёта нормы (FR-04)."""

from __future__ import annotations

from datetime import date, timedelta

from PySide6.QtCore import QEvent, QObject, Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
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

        # Заголовок страницы
        header_row = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        page_title = QLabel("Цели и суточная норма")
        page_title.setObjectName("PageTitle")
        page_sub = QLabel("Расчёт базового обмена (BMR), TDEE и тренировочного ориентира под выбранную цель")
        page_sub.setObjectName("PageSubtitle")
        title_box.addWidget(page_title)
        title_box.addWidget(page_sub)

        save_btn = QPushButton("Сохранить профиль и цель")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self._save_profile)

        header_row.addLayout(title_box)
        header_row.addStretch()
        header_row.addWidget(save_btn)

        # Горизонтальные карточки выбора из 3 целей
        goals_row = QHBoxLayout()
        goals_row.setSpacing(12)
        self._goal_btn_group = QButtonGroup(self)
        self._goal_radios: dict[GoalType, QRadioButton] = {}
        self._goal_cards: dict[GoalType, QFrame] = {}

        goal_meta = {
            GoalType.LOSE: ("−400 ккал/сут", "Дефицит калорий и 1800 ккал/нед тренировок"),
            GoalType.MAINTAIN: ("Баланс TDEE", "Поддержание веса и 1200 ккал/нед тренировок"),
            GoalType.GAIN: ("+350 ккал/сут", "Профицит для массы и 1400 ккал/нед тренировок"),
        }
        for goal in (GoalType.LOSE, GoalType.MAINTAIN, GoalType.GAIN):
            card = QFrame()
            card.setObjectName("GoalOptionCard")
            card.setCursor(Qt.CursorShape.PointingHandCursor)
            c_layout = QVBoxLayout(card)
            c_layout.setContentsMargins(14, 12, 14, 12)
            c_layout.setSpacing(4)

            radio = QRadioButton(GOAL_LABELS_RU[goal])
            badge = QLabel(goal_meta[goal][0])
            badge.setStyleSheet("color: #2563EB; font-size: 12px; font-weight: 700;")
            hint = QLabel(goal_meta[goal][1])
            hint.setObjectName("MutedLabel")
            hint.setWordWrap(True)

            c_layout.addWidget(radio)
            c_layout.addWidget(badge)
            c_layout.addWidget(hint)

            self._goal_radios[goal] = radio
            self._goal_cards[goal] = card
            self._goal_btn_group.addButton(radio)
            radio.toggled.connect(self._on_inputs_changed)
            card.installEventFilter(self)
            goals_row.addWidget(card, stretch=1)

        # Нижняя сетка: слева параметры профиля, справа расчёты и прогресс
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(14)

        left_card = QFrame()
        left_card.setObjectName("Card")
        left_layout = QVBoxLayout(left_card)
        left_layout.setContentsMargins(18, 16, 18, 16)
        left_layout.setSpacing(12)

        form_title = QLabel("Антропометрия и активность")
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

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(10)
        grid.addWidget(QLabel("Пол:"), 0, 0)
        grid.addWidget(QLabel("Возраст:"), 0, 1)
        grid.addWidget(self._sex_combo, 1, 0)
        grid.addWidget(self._age_spin, 1, 1)

        grid.addWidget(QLabel("Рост:"), 2, 0)
        grid.addWidget(QLabel("Текущий вес:"), 2, 1)
        grid.addWidget(self._height_spin, 3, 0)
        grid.addWidget(self._weight_spin, 3, 1)

        grid.addWidget(QLabel("Уровень активности:"), 4, 0, 1, 2)
        grid.addWidget(self._activity_combo, 5, 0, 1, 2)
        left_layout.addLayout(grid)

        self._save_status = QLabel("")
        self._save_status.setStyleSheet("color: #059669; font-weight: 600;")
        left_layout.addWidget(self._save_status)
        left_layout.addStretch()

        right_card = QFrame()
        right_card.setObjectName("Card")
        right_layout = QVBoxLayout(right_card)
        right_layout.setContentsMargins(18, 16, 18, 16)
        right_layout.setSpacing(14)

        result_title = QLabel("Персональная норма калорий")
        result_title.setObjectName("SectionTitle")
        right_layout.addWidget(result_title)

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(10)
        c_bmr, self._bmr_val = create_kpi_card("Базовый обмен (BMR)", accent="Blue", icon_kind="clock")
        c_tdee, self._tdee_val = create_kpi_card("Поддержание (TDEE)", accent="Purple", icon_kind="analytics")
        c_target, self._target_val = create_kpi_card("Целевая норма", accent="Green", icon_kind="goals")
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
            "Формула Миффлина — Сан-Жеора: TDEE = BMR × активность. "
            "«Похудеть»: −400 ккал/сут • «Сохранить»: 0 ккал • «Набрать»: +350 ккал/сут."
        )
        formula_note.setWordWrap(True)
        formula_note.setObjectName("MutedLabel")
        right_layout.addWidget(formula_note)
        right_layout.addStretch()

        bottom_row.addWidget(left_card, stretch=2)
        bottom_row.addWidget(right_card, stretch=3)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(12)
        root.addLayout(header_row)
        root.addLayout(goals_row)
        root.addLayout(bottom_row, stretch=1)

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

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802
        if event.type() == QEvent.Type.MouseButtonRelease:
            for goal, card in self._goal_cards.items():
                if watched is card:
                    self._goal_radios[goal].setChecked(True)
                    return True
        return super().eventFilter(watched, event)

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

    def _update_goal_card_styles(self, active_goal: GoalType) -> None:
        for goal, card in self._goal_cards.items():
            card.setObjectName("GoalOptionCardSelected" if goal == active_goal else "GoalOptionCard")
            card.style().unpolish(card)
            card.style().polish(card)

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
        self._save_status.setText("Есть несохранённые изменения — нажмите «Сохранить профиль и цель»")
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
        self._update_goal_card_styles(profile.goal)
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
        week_workouts = [
            w
            for w in self._repo.list_workouts(
                start_date=today - timedelta(days=6),
                end_date=today,
            )
            if w.is_completed
        ]
        burned_7d = sum(w.total_calories for w in week_workouts)
        target_7d = norm.weekly_workout_target_kcal
        pct = min(100, int(round((burned_7d / target_7d) * 100))) if target_7d > 0 else 0

        self._weekly_label.setText(
            f"Выполнено за 7 дней: {burned_7d:.1f} из {target_7d:.0f} ккал ({pct}% от ориентира)"
        )
        self._weekly_bar.setValue(pct)
        self._weekly_bar.setFormat(f"{pct}%")
