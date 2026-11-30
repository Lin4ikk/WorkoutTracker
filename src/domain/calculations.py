"""Расчёты расхода калорий, норм под цели и аналитики по журналу."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Sequence

from .models import (
    ACTIVITY_MULTIPLIERS,
    DailyCaloriesPoint,
    GoalType,
    MuscleGroupStats,
    NormResult,
    PeriodAnalytics,
    Sex,
    UserProfile,
    Workout,
)

_GOAL_CONFIG: dict[GoalType, tuple[float, float, str]] = {
    GoalType.LOSE: (
        -400.0,
        1800.0,
        "Умеренный дефицит −400 ккал/день и повышенный тренировочный расход для снижения веса.",
    ),
    GoalType.MAINTAIN: (
        0.0,
        1200.0,
        "Баланс калорий на уровне поддерживающего расхода (TDEE) для удержания формы.",
    ),
    GoalType.GAIN: (
        350.0,
        1400.0,
        "Умеренный профицит +350 ккал/день при силовых тренировках для набора мышечной массы.",
    ),
}


def calculate_entry_calories(duration_min: float, kcal_per_min: float) -> float:
    """Рассчитывает расход калорий для одного упражнения (длительность * ккал/мин)."""
    if duration_min <= 0 or kcal_per_min <= 0:
        raise ValueError("Длительность и ккал/минуту должны быть положительными.")
    return round(float(duration_min) * float(kcal_per_min), 1)


def calculate_norm(profile: UserProfile) -> NormResult:
    """Рассчитывает BMR (Миффлин — Сан-Жеор), TDEE и норму калорий под цель."""
    base = 10.0 * profile.weight_kg + 6.25 * profile.height_cm - 5.0 * profile.age
    bmr = base + 5.0 if profile.sex == Sex.MALE else base - 161.0
    tdee = bmr * ACTIVITY_MULTIPLIERS[profile.activity_level]

    delta, weekly_workout_target, description = _GOAL_CONFIG[profile.goal]
    min_safe_kcal = 1200.0 if profile.sex == Sex.FEMALE else 1400.0
    target_intake = max(min_safe_kcal, tdee + delta)

    return NormResult(
        goal=profile.goal,
        bmr_kcal=round(bmr, 1),
        tdee_kcal=round(tdee, 1),
        target_intake_kcal=round(target_intake, 1),
        calorie_delta_kcal=round(target_intake - tdee, 1),
        weekly_workout_target_kcal=weekly_workout_target,
        goal_description=description,
    )


def build_period_analytics(
    workouts: Sequence[Workout],
    start_date: date,
    end_date: date,
    *,
    completed_only: bool = True,
) -> PeriodAnalytics:
    """Строит сводку и данные для графиков по дням и группам мышц за [start_date, end_date]."""
    if end_date < start_date:
        raise ValueError("Дата окончания периода не может быть раньше даты начала.")

    filtered = [
        w
        for w in workouts
        if start_date <= w.workout_date <= end_date and (not completed_only or w.is_completed)
    ]

    by_day: dict[date, list[Workout]] = {}
    muscle_totals: dict[str, list[float | int]] = {}  # [calories, sets, duration]

    for workout in filtered:
        by_day.setdefault(workout.workout_date, []).append(workout)
        for entry in workout.entries:
            bucket = muscle_totals.setdefault(entry.muscle_group, [0.0, 0, 0.0])
            bucket[0] = float(bucket[0]) + entry.calories_burned
            bucket[1] = int(bucket[1]) + entry.sets_count
            bucket[2] = float(bucket[2]) + entry.duration_min

    daily_points: list[DailyCaloriesPoint] = []
    cur = start_date
    while cur <= end_date:
        day_workouts = by_day.get(cur, [])
        daily_points.append(
            DailyCaloriesPoint(
                day=cur,
                calories=round(sum(w.total_calories for w in day_workouts), 1),
                duration_min=round(sum(w.total_duration_min for w in day_workouts), 1),
                workouts_count=len(day_workouts),
            )
        )
        cur += timedelta(days=1)

    total_calories = round(sum(w.total_calories for w in filtered), 1)
    total_duration = round(sum(w.total_duration_min for w in filtered), 1)
    total_sets = sum(w.total_sets for w in filtered)

    muscle_stats: list[MuscleGroupStats] = []
    for group, (kcal, sets_cnt, dur) in muscle_totals.items():
        share = round((float(kcal) / total_calories) * 100.0, 1) if total_calories > 0 else 0.0
        muscle_stats.append(
            MuscleGroupStats(
                muscle_group=group,
                calories=round(float(kcal), 1),
                total_sets=int(sets_cnt),
                duration_min=round(float(dur), 1),
                share_percent=share,
            )
        )
    muscle_stats.sort(key=lambda item: (-item.calories, item.muscle_group))

    return PeriodAnalytics(
        start_date=start_date,
        end_date=end_date,
        workouts_count=len(filtered),
        total_calories=total_calories,
        total_duration_min=total_duration,
        total_sets=total_sets,
        daily_points=tuple(daily_points),
        muscle_stats=tuple(muscle_stats),
    )
