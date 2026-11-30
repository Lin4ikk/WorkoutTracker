"""Доменные модели для учёта упражнений, тренировок и целей пользователя."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum

MUSCLE_GROUPS: tuple[str, ...] = (
    "Грудь",
    "Спина",
    "Ноги",
    "Плечи",
    "Руки",
    "Пресс",
    "Кардио",
    "Всё тело",
)


class Sex(str, Enum):
    """Пол пользователя для расчёта базового обмена веществ."""

    MALE = "male"
    FEMALE = "female"


SEX_LABELS_RU: dict[Sex, str] = {
    Sex.MALE: "Мужской",
    Sex.FEMALE: "Женский",
}


class ActivityLevel(str, Enum):
    """Уровень повседневной физической активности."""

    SEDENTARY = "sedentary"
    LIGHT = "light"
    MODERATE = "moderate"
    HIGH = "high"
    EXTREME = "extreme"


ACTIVITY_MULTIPLIERS: dict[ActivityLevel, float] = {
    ActivityLevel.SEDENTARY: 1.2,
    ActivityLevel.LIGHT: 1.375,
    ActivityLevel.MODERATE: 1.55,
    ActivityLevel.HIGH: 1.725,
    ActivityLevel.EXTREME: 1.9,
}

ACTIVITY_LABELS_RU: dict[ActivityLevel, str] = {
    ActivityLevel.SEDENTARY: "Минимальная (сидячая работа)",
    ActivityLevel.LIGHT: "Лёгкая (1–3 тренировки в нед.)",
    ActivityLevel.MODERATE: "Умеренная (3–5 тренировок в нед.)",
    ActivityLevel.HIGH: "Высокая (6–7 тренировок в нед.)",
    ActivityLevel.EXTREME: "Очень высокая (интенсивный спорт)",
}


class GoalType(str, Enum):
    """Цель тренировок и питания пользователя."""

    LOSE = "lose"
    MAINTAIN = "maintain"
    GAIN = "gain"


GOAL_LABELS_RU: dict[GoalType, str] = {
    GoalType.LOSE: "Похудеть",
    GoalType.MAINTAIN: "Сохранить",
    GoalType.GAIN: "Набрать",
}


@dataclass(frozen=True)
class Exercise:
    """Элемент справочника упражнений."""

    id: int | None
    name: str
    muscle_group: str
    kcal_per_min: float
    created_at: str = ""

    def __post_init__(self) -> None:
        cleaned_name = self.name.strip()
        if not cleaned_name:
            raise ValueError("Название упражнения не может быть пустым.")
        if self.muscle_group not in MUSCLE_GROUPS:
            raise ValueError(f"Неизвестная группа мышц: {self.muscle_group}.")
        if self.kcal_per_min <= 0 or self.kcal_per_min > 50:
            raise ValueError("Расход ккал/минуту должен быть больше 0 и не выше 50.")

        object.__setattr__(self, "name", cleaned_name)
        object.__setattr__(self, "kcal_per_min", round(float(self.kcal_per_min), 2))


@dataclass(frozen=True)
class WorkoutEntry:
    """Строка упражнения и подходов внутри конкретной тренировки."""

    id: int | None
    workout_id: int | None
    exercise_id: int | None
    exercise_name: str
    muscle_group: str
    kcal_per_min: float
    sets_count: int
    reps: int
    weight_kg: float
    duration_min: float

    def __post_init__(self) -> None:
        cleaned_name = self.exercise_name.strip()
        if not cleaned_name:
            raise ValueError("Название упражнения в подходе не может быть пустым.")
        if self.muscle_group not in MUSCLE_GROUPS:
            raise ValueError(f"Неизвестная группа мышц: {self.muscle_group}.")
        if self.kcal_per_min <= 0:
            raise ValueError("Показатель ккал/минуту должен быть больше 0.")
        if self.sets_count < 1:
            raise ValueError("Количество подходов должно быть не меньше 1.")
        if self.reps < 0:
            raise ValueError("Количество повторений не может быть отрицательным.")
        if self.weight_kg < 0:
            raise ValueError("Вес отягощения не может быть отрицательным.")
        if self.duration_min <= 0:
            raise ValueError("Длительность выполнения должна быть больше 0 минут.")

        object.__setattr__(self, "exercise_name", cleaned_name)
        object.__setattr__(self, "kcal_per_min", round(float(self.kcal_per_min), 2))
        object.__setattr__(self, "sets_count", int(self.sets_count))
        object.__setattr__(self, "reps", int(self.reps))
        object.__setattr__(self, "weight_kg", round(float(self.weight_kg), 2))
        object.__setattr__(self, "duration_min", round(float(self.duration_min), 1))

    @property
    def calories_burned(self) -> float:
        """Расход калорий на данное упражнение с учётом длительности."""
        return round(self.duration_min * self.kcal_per_min, 1)


@dataclass(frozen=True)
class Workout:
    """Тренировочная сессия, содержащая одну или несколько записей упражнений."""

    id: int | None
    workout_date: date
    title: str
    notes: str = ""
    entries: tuple[WorkoutEntry, ...] = ()
    created_at: str = ""
    is_completed: bool = True

    def __post_init__(self) -> None:
        cleaned_title = self.title.strip()
        if not cleaned_title:
            raise ValueError("Название тренировки не может быть пустым.")
        if not self.entries:
            raise ValueError("Тренировка должна содержать хотя бы одно упражнение с подходами.")

        object.__setattr__(self, "title", cleaned_title)
        object.__setattr__(self, "notes", self.notes.strip())
        object.__setattr__(self, "entries", tuple(self.entries))
        object.__setattr__(self, "is_completed", bool(self.is_completed))

    @property
    def total_calories(self) -> float:
        """Суммарный расход калорий за тренировку."""
        return round(sum(entry.calories_burned for entry in self.entries), 1)

    @property
    def total_duration_min(self) -> float:
        """Суммарная длительность тренировки в минутах."""
        return round(sum(entry.duration_min for entry in self.entries), 1)

    @property
    def total_sets(self) -> int:
        """Суммарное количество подходов за тренировку."""
        return sum(entry.sets_count for entry in self.entries)


@dataclass(frozen=True)
class UserProfile:
    """Антропометрические параметры и выбранная цель пользователя."""

    sex: Sex = Sex.MALE
    age: int = 21
    height_cm: float = 176.0
    weight_kg: float = 72.0
    activity_level: ActivityLevel = ActivityLevel.MODERATE
    goal: GoalType = GoalType.MAINTAIN

    def __post_init__(self) -> None:
        if not 12 <= self.age <= 100:
            raise ValueError("Возраст должен быть в диапазоне от 12 до 100 лет.")
        if not 100 <= self.height_cm <= 250:
            raise ValueError("Рост должен быть в диапазоне от 100 до 250 см.")
        if not 30 <= self.weight_kg <= 300:
            raise ValueError("Вес должен быть в диапазоне от 30 до 300 кг.")

        object.__setattr__(self, "sex", Sex(self.sex))
        object.__setattr__(self, "age", int(self.age))
        object.__setattr__(self, "height_cm", round(float(self.height_cm), 1))
        object.__setattr__(self, "weight_kg", round(float(self.weight_kg), 1))
        object.__setattr__(self, "activity_level", ActivityLevel(self.activity_level))
        object.__setattr__(self, "goal", GoalType(self.goal))


@dataclass(frozen=True)
class NormResult:
    """Результат расчёта суточной нормы калорий и тренировочного ориентира."""

    goal: GoalType
    bmr_kcal: float
    tdee_kcal: float
    target_intake_kcal: float
    calorie_delta_kcal: float
    weekly_workout_target_kcal: float
    goal_description: str


@dataclass(frozen=True)
class DailyCaloriesPoint:
    """Суммарная активность по одному дню для графика по дням."""

    day: date
    calories: float
    duration_min: float
    workouts_count: int


@dataclass(frozen=True)
class MuscleGroupStats:
    """Агрегированная нагрузка по одной группе мышц."""

    muscle_group: str
    calories: float
    total_sets: int
    duration_min: float
    share_percent: float


@dataclass(frozen=True)
class PeriodAnalytics:
    """Аналитическая сводка по журналу тренировок за период."""

    start_date: date
    end_date: date
    workouts_count: int
    total_calories: float
    total_duration_min: float
    total_sets: int
    daily_points: tuple[DailyCaloriesPoint, ...]
    muscle_stats: tuple[MuscleGroupStats, ...]
