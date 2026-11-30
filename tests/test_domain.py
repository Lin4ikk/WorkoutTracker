"""Модульные тесты доменной логики: валидация, расчёт калорий, норм под цели и аналитики."""

from __future__ import annotations

from datetime import date, timedelta
import pytest

from src.domain.calculations import build_period_analytics, calculate_entry_calories, calculate_norm
from src.domain.models import (
    ActivityLevel,
    Exercise,
    GoalType,
    Sex,
    UserProfile,
    Workout,
    WorkoutEntry,
)


def test_exercise_validation() -> None:
    ex = Exercise(id=1, name="  Жим штанги  ", muscle_group="Грудь", kcal_per_min=6.556)
    assert ex.name == "Жим штанги"
    assert ex.kcal_per_min == 6.56

    with pytest.raises(ValueError):
        Exercise(id=None, name="   ", muscle_group="Грудь", kcal_per_min=5.0)
    with pytest.raises(ValueError):
        Exercise(id=None, name="Бег", muscle_group="Неизвестная", kcal_per_min=8.0)
    with pytest.raises(ValueError):
        Exercise(id=None, name="Бег", muscle_group="Кардио", kcal_per_min=0.0)


def test_workout_entry_and_workout_calories() -> None:
    e1 = WorkoutEntry(
        id=None,
        workout_id=None,
        exercise_id=1,
        exercise_name="Приседания",
        muscle_group="Ноги",
        kcal_per_min=8.5,
        sets_count=4,
        reps=10,
        weight_kg=70.0,
        duration_min=20.0,
    )
    e2 = WorkoutEntry(
        id=None,
        workout_id=None,
        exercise_id=2,
        exercise_name="Планка",
        muscle_group="Пресс",
        kcal_per_min=4.2,
        sets_count=3,
        reps=1,
        weight_kg=0.0,
        duration_min=5.0,
    )
    assert e1.calories_burned == 170.0
    assert calculate_entry_calories(5.0, 4.2) == 21.0

    workout = Workout(
        id=None,
        workout_date=date(2026, 11, 20),
        title="Силовая",
        notes="  хороший темп  ",
        entries=(e1, e2),
    )
    assert workout.notes == "хороший темп"
    assert workout.total_calories == 191.0
    assert workout.total_duration_min == 25.0
    assert workout.total_sets == 7

    with pytest.raises(ValueError):
        Workout(id=None, workout_date=date.today(), title="Пустая", entries=())


def test_calculate_norm_for_three_goals() -> None:
    base_kwargs = dict(
        sex=Sex.MALE,
        age=25,
        height_cm=180.0,
        weight_kg=80.0,
        activity_level=ActivityLevel.MODERATE,
    )
    # BMR = 10*80 + 6.25*180 - 5*25 + 5 = 800 + 1125 - 125 + 5 = 1805
    # TDEE = 1805 * 1.55 = 2797.75 -> 2797.8
    maintain = calculate_norm(UserProfile(goal=GoalType.MAINTAIN, **base_kwargs))
    lose = calculate_norm(UserProfile(goal=GoalType.LOSE, **base_kwargs))
    gain = calculate_norm(UserProfile(goal=GoalType.GAIN, **base_kwargs))

    assert maintain.bmr_kcal == 1805.0
    assert maintain.tdee_kcal == 2797.8
    assert maintain.target_intake_kcal == 2797.8
    assert maintain.calorie_delta_kcal == 0.0

    assert lose.target_intake_kcal == 2397.8
    assert lose.calorie_delta_kcal == -400.0
    assert lose.weekly_workout_target_kcal > maintain.weekly_workout_target_kcal

    assert gain.target_intake_kcal == 3147.8
    assert gain.calorie_delta_kcal == 350.0


def test_calculate_norm_female_safe_floor() -> None:
    profile = UserProfile(
        sex=Sex.FEMALE,
        age=50,
        height_cm=150.0,
        weight_kg=45.0,
        activity_level=ActivityLevel.SEDENTARY,
        goal=GoalType.LOSE,
    )
    norm = calculate_norm(profile)
    assert norm.target_intake_kcal >= 1200.0


def test_build_period_analytics() -> None:
    d0 = date(2026, 11, 20)
    d2 = date(2026, 11, 22)
    w1 = Workout(
        id=1,
        workout_date=d0,
        title="День 1",
        entries=(
            WorkoutEntry(None, 1, 1, "Жим", "Грудь", 6.0, 4, 10, 60.0, 20.0),  # 120
            WorkoutEntry(None, 1, 2, "Пресс", "Пресс", 5.0, 3, 20, 0.0, 10.0),  # 50
        ),
    )
    w2 = Workout(
        id=2,
        workout_date=d2,
        title="День 3",
        entries=(
            WorkoutEntry(None, 2, 1, "Отжимания", "Грудь", 7.0, 3, 15, 0.0, 10.0),  # 70
        ),
    )
    out_of_range = Workout(
        id=3,
        workout_date=d0 - timedelta(days=5),
        title="Старая",
        entries=(
            WorkoutEntry(None, 3, 1, "Бег", "Кардио", 10.0, 1, 0, 0.0, 30.0),
        ),
    )
    planned_not_done = Workout(
        id=4,
        workout_date=d2,
        title="Запланированная",
        is_completed=False,
        entries=(
            WorkoutEntry(None, 4, 1, "Жим", "Грудь", 6.0, 3, 10, 50.0, 20.0),
        ),
    )

    analytics = build_period_analytics(
        [w1, w2, out_of_range, planned_not_done],
        start_date=d0,
        end_date=d2,
    )
    assert analytics.workouts_count == 2
    assert analytics.total_calories == 240.0
    assert analytics.total_duration_min == 40.0
    assert analytics.total_sets == 10
    assert len(analytics.daily_points) == 3
    assert analytics.daily_points[0].calories == 170.0
    assert analytics.daily_points[1].calories == 0.0
    assert analytics.daily_points[2].calories == 70.0

    assert len(analytics.muscle_stats) == 2
    assert analytics.muscle_stats[0].muscle_group == "Грудь"
    assert analytics.muscle_stats[0].calories == 190.0
    assert analytics.muscle_stats[0].share_percent == 79.2
    assert analytics.muscle_stats[1].muscle_group == "Пресс"
    assert analytics.muscle_stats[1].share_percent == 20.8

    with pytest.raises(ValueError):
        build_period_analytics([], start_date=d2, end_date=d0)
