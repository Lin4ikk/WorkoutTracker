"""Интеграционные тесты SQLite-репозитория: чистый запуск, CRUD, снимки, профиль."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
import sys
import pytest

from src.domain.models import ActivityLevel, GoalType, Sex, UserProfile, WorkoutEntry
from src.storage.repository import DEFAULT_EXERCISES, WorkoutRepository


def test_clean_db_initialization_seeds_defaults_once(tmp_path: Path) -> None:
    db_file = tmp_path / "nested" / "workouts.db"
    assert not db_file.exists()

    repo = WorkoutRepository(db_file)
    assert db_file.exists()

    exercises = repo.list_exercises()
    assert len(exercises) == len(DEFAULT_EXERCISES)

    # Удаляем одно упражнение и переоткрываем репозиторий — удалённое не должно вернуться
    first_id = exercises[0].id
    assert first_id is not None
    assert repo.delete_exercise(first_id) is True

    reopened = WorkoutRepository(db_file)
    assert len(reopened.list_exercises()) == len(DEFAULT_EXERCISES) - 1


def test_exercise_crud_and_filters(tmp_path: Path) -> None:
    repo = WorkoutRepository(tmp_path / "test.db", seed_defaults=False)

    ex1 = repo.create_exercise("Жим гантелей", "Грудь", 6.2)
    ex2 = repo.create_exercise("Бег трусцой", "Кардио", 9.8)
    assert ex1.id is not None and ex2.id is not None

    with pytest.raises(ValueError):
        repo.create_exercise("жим гантелей", "Грудь", 5.0)

    assert len(repo.list_exercises(search="жим")) == 1
    assert len(repo.list_exercises(muscle_group="Кардио")) == 1

    updated = repo.update_exercise(ex1.id, "Жим на наклонной", "Грудь", 6.8)
    assert updated.name == "Жим на наклонной"
    assert updated.kcal_per_min == 6.8

    assert repo.delete_exercise(ex2.id) is True
    assert repo.get_exercise(ex2.id) is None


def test_workout_crud_period_filter_and_snapshot_preservation(tmp_path: Path) -> None:
    repo = WorkoutRepository(tmp_path / "test.db", seed_defaults=False)
    ex = repo.create_exercise("Приседания", "Ноги", 8.5)
    assert ex.id is not None

    d1 = date(2026, 11, 25)
    d2 = date(2026, 11, 28)

    created = repo.create_workout(
        workout_date=d1,
        title="День ног",
        notes="Тяжело, но уверенно",
        entries=[
            WorkoutEntry(None, None, ex.id, ex.name, ex.muscle_group, ex.kcal_per_min, 4, 8, 80.0, 20.0)
        ],
    )
    assert created.id is not None
    assert created.total_calories == 170.0

    # Изменяем и затем удаляем упражнение в справочнике — история прошлой тренировки сохраняется
    repo.update_exercise(ex.id, "Приседания со штангой", "Ноги", 12.0)
    repo.delete_exercise(ex.id)

    fetched = repo.get_workout(created.id)
    assert fetched is not None
    assert fetched.entries[0].exercise_name == "Приседания"
    assert fetched.entries[0].kcal_per_min == 8.5
    assert fetched.total_calories == 170.0
    assert fetched.entries[0].exercise_id is None

    # Редактирование тренировки
    updated = repo.update_workout(
        created.id,
        workout_date=d2,
        title="День ног (обновлённый)",
        notes="Добавил кардио",
        entries=[
            WorkoutEntry(None, None, None, "Приседания", "Ноги", 8.5, 5, 8, 85.0, 24.0),
            WorkoutEntry(None, None, None, "Велотренажёр", "Кардио", 8.0, 1, 0, 0.0, 15.0),
        ],
    )
    assert updated.total_sets == 6
    assert updated.total_calories == 324.0

    # Фильтр по периоду
    assert len(repo.list_workouts(start_date=d1, end_date=d1)) == 0
    assert len(repo.list_workouts(start_date=d2, end_date=d2)) == 1

    assert repo.delete_workout(created.id) is True
    assert repo.list_workouts() == []


def test_profile_persistence_and_demo_seed(tmp_path: Path) -> None:
    repo = WorkoutRepository(tmp_path / "test.db")

    profile = UserProfile(
        sex=Sex.FEMALE,
        age=24,
        height_cm=168.0,
        weight_kg=60.0,
        activity_level=ActivityLevel.HIGH,
        goal=GoalType.LOSE,
    )
    repo.save_profile(profile)

    reloaded = WorkoutRepository(tmp_path / "test.db")
    assert reloaded.get_profile() == profile

    ref = date(2026, 11, 30)
    count = reloaded.seed_demo_workouts(reference_date=ref)
    assert count == 7
    workouts = reloaded.list_workouts(start_date=ref - timedelta(days=14), end_date=ref)
    assert len(workouts) == 7

    planned_today = [w for w in workouts if not w.is_completed]
    assert len(planned_today) == 1
    assert planned_today[0].id is not None

    toggled = reloaded.set_workout_completed(planned_today[0].id, True)
    assert toggled.is_completed is True
    fetched_again = reloaded.get_workout(planned_today[0].id)
    assert fetched_again is not None and fetched_again.is_completed is True


def test_default_db_path_supports_frozen_exe(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from src.storage.database import get_default_db_path

    fake_exe = tmp_path / "portable" / "WorkoutTracker.exe"
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(fake_exe))
    assert get_default_db_path() == fake_exe.parent / "data" / "workouts.db"
