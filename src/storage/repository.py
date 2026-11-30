"""Репозиторий для работы со справочником упражнений, журналом тренировок и профилем."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
import sqlite3
from typing import Sequence

from src.domain.models import (
    ActivityLevel,
    Exercise,
    GoalType,
    Sex,
    UserProfile,
    Workout,
    WorkoutEntry,
)
from .database import connect, init_db

DEFAULT_EXERCISES: tuple[tuple[str, str, float], ...] = (
    ("Жим штанги лёжа", "Грудь", 6.5),
    ("Отжимания от пола", "Грудь", 7.0),
    ("Разводка гантелей лёжа", "Грудь", 5.2),
    ("Подтягивания на перекладине", "Спина", 8.0),
    ("Тяга штанги в наклоне", "Спина", 6.8),
    ("Приседания со штангой", "Ноги", 8.5),
    ("Выпады с гантелями", "Ноги", 7.2),
    ("Жим гантелей сидя", "Плечи", 6.0),
    ("Махи гантелями в стороны", "Плечи", 4.8),
    ("Подъём гантелей на бицепс", "Руки", 4.5),
    ("Французский жим", "Руки", 4.6),
    ("Скручивания на пресс", "Пресс", 5.5),
    ("Планка", "Пресс", 4.2),
    ("Бег на дорожке", "Кардио", 10.5),
    ("Велотренажёр", "Кардио", 8.2),
    ("Бёрпи", "Всё тело", 11.0),
)


def _row_to_exercise(row: sqlite3.Row) -> Exercise:
    return Exercise(
        id=int(row["id"]),
        name=str(row["name"]),
        muscle_group=str(row["muscle_group"]),
        kcal_per_min=float(row["kcal_per_min"]),
        created_at=str(row["created_at"]),
    )


def _row_to_entry(row: sqlite3.Row) -> WorkoutEntry:
    return WorkoutEntry(
        id=int(row["id"]),
        workout_id=int(row["workout_id"]),
        exercise_id=int(row["exercise_id"]) if row["exercise_id"] is not None else None,
        exercise_name=str(row["exercise_name"]),
        muscle_group=str(row["muscle_group"]),
        kcal_per_min=float(row["kcal_per_min"]),
        sets_count=int(row["sets_count"]),
        reps=int(row["reps"]),
        weight_kg=float(row["weight_kg"]),
        duration_min=float(row["duration_min"]),
    )


class WorkoutRepository:
    """Обеспечивает хранение и чтение данных приложения в SQLite."""

    def __init__(self, db_path: Path | str, *, seed_defaults: bool = True) -> None:
        self.db_path = db_path
        init_db(self.db_path)
        self._ensure_initial_state(seed_defaults=seed_defaults)

    def _ensure_initial_state(self, *, seed_defaults: bool) -> None:
        now_iso = datetime.now().isoformat(timespec="seconds")
        with connect(self.db_path) as conn:
            profile_row = conn.execute("SELECT 1 FROM user_profile WHERE id = 1").fetchone()
            if profile_row is None:
                default_profile = UserProfile()
                conn.execute(
                    """
                    INSERT INTO user_profile (
                        id, sex, age, height_cm, weight_kg, activity_level, goal, updated_at
                    )
                    VALUES (1, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        default_profile.sex.value,
                        default_profile.age,
                        default_profile.height_cm,
                        default_profile.weight_kg,
                        default_profile.activity_level.value,
                        default_profile.goal.value,
                        now_iso,
                    ),
                )

            if seed_defaults:
                meta_row = conn.execute(
                    "SELECT value FROM app_meta WHERE key = 'seeded_defaults'"
                ).fetchone()
                if meta_row is None:
                    for name, group, kcal in DEFAULT_EXERCISES:
                        validated = Exercise(
                            id=None,
                            name=name,
                            muscle_group=group,
                            kcal_per_min=kcal,
                            created_at=now_iso,
                        )
                        conn.execute(
                            """
                            INSERT OR IGNORE INTO exercises (name, muscle_group, kcal_per_min, created_at)
                            VALUES (?, ?, ?, ?)
                            """,
                            (
                                validated.name,
                                validated.muscle_group,
                                validated.kcal_per_min,
                                validated.created_at,
                            ),
                        )
                    conn.execute(
                        "INSERT INTO app_meta (key, value) VALUES ('seeded_defaults', '1')"
                    )
            conn.commit()

    # -------------------- Справочник упражнений (FR-01, FR-07) --------------------

    def list_exercises(
        self,
        *,
        search: str = "",
        muscle_group: str | None = None,
    ) -> list[Exercise]:
        """Возвращает упражнения с регистронезависимым поиском (включая кириллицу) и фильтром."""
        query = "SELECT * FROM exercises WHERE 1 = 1"
        params: list[object] = []

        if muscle_group and muscle_group != "Все":
            query += " AND muscle_group = ?"
            params.append(muscle_group)

        with connect(self.db_path) as conn:
            rows = conn.execute(query, params).fetchall()

        items = [_row_to_exercise(row) for row in rows]
        needle = search.strip().casefold()
        if needle:
            items = [ex for ex in items if needle in ex.name.casefold()]
        items.sort(key=lambda ex: (ex.muscle_group.casefold(), ex.name.casefold()))
        return items

    def _ensure_unique_exercise_name(
        self,
        conn: sqlite3.Connection,
        name: str,
        *,
        exclude_id: int | None = None,
    ) -> None:
        rows = conn.execute("SELECT id, name FROM exercises").fetchall()
        target = name.casefold()
        for row in rows:
            if exclude_id is not None and int(row["id"]) == exclude_id:
                continue
            if str(row["name"]).casefold() == target:
                raise ValueError(f"Упражнение «{name}» уже существует в справочнике.")

    def get_exercise(self, exercise_id: int) -> Exercise | None:
        """Возвращает упражнение по ID или None."""
        with connect(self.db_path) as conn:
            row = conn.execute("SELECT * FROM exercises WHERE id = ?", (exercise_id,)).fetchone()
        return _row_to_exercise(row) if row is not None else None

    def create_exercise(self, name: str, muscle_group: str, kcal_per_min: float) -> Exercise:
        """Добавляет новое упражнение в справочник."""
        now_iso = datetime.now().isoformat(timespec="seconds")
        validated = Exercise(
            id=None,
            name=name,
            muscle_group=muscle_group,
            kcal_per_min=kcal_per_min,
            created_at=now_iso,
        )
        try:
            with connect(self.db_path) as conn:
                self._ensure_unique_exercise_name(conn, validated.name)
                cursor = conn.execute(
                    """
                    INSERT INTO exercises (name, muscle_group, kcal_per_min, created_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        validated.name,
                        validated.muscle_group,
                        validated.kcal_per_min,
                        validated.created_at,
                    ),
                )
                conn.commit()
                new_id = int(cursor.lastrowid)
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Упражнение «{validated.name}» уже существует в справочнике.") from exc

        return Exercise(
            id=new_id,
            name=validated.name,
            muscle_group=validated.muscle_group,
            kcal_per_min=validated.kcal_per_min,
            created_at=validated.created_at,
        )

    def update_exercise(
        self,
        exercise_id: int,
        name: str,
        muscle_group: str,
        kcal_per_min: float,
    ) -> Exercise:
        """Обновляет существующее упражнение в справочнике."""
        existing = self.get_exercise(exercise_id)
        if existing is None:
            raise KeyError(f"Упражнение с id={exercise_id} не найдено.")

        validated = Exercise(
            id=exercise_id,
            name=name,
            muscle_group=muscle_group,
            kcal_per_min=kcal_per_min,
            created_at=existing.created_at,
        )
        try:
            with connect(self.db_path) as conn:
                self._ensure_unique_exercise_name(conn, validated.name, exclude_id=exercise_id)
                conn.execute(
                    """
                    UPDATE exercises
                    SET name = ?, muscle_group = ?, kcal_per_min = ?
                    WHERE id = ?
                    """,
                    (
                        validated.name,
                        validated.muscle_group,
                        validated.kcal_per_min,
                        exercise_id,
                    ),
                )
                conn.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Упражнение «{validated.name}» уже существует в справочнике.") from exc
        return validated

    def delete_exercise(self, exercise_id: int) -> bool:
        """Удаляет упражнение из справочника (история прошлых тренировок сохраняется)."""
        with connect(self.db_path) as conn:
            cursor = conn.execute("DELETE FROM exercises WHERE id = ?", (exercise_id,))
            conn.commit()
            return cursor.rowcount > 0

    # -------------------- Журнал тренировок (FR-02, FR-05, FR-07) --------------------

    def create_workout(
        self,
        workout_date: date,
        title: str,
        notes: str,
        entries: Sequence[WorkoutEntry],
        *,
        is_completed: bool = True,
    ) -> Workout:
        """Сохраняет тренировку вместе с её подходами в одной транзакции."""
        now_iso = datetime.now().isoformat(timespec="seconds")
        validated = Workout(
            id=None,
            workout_date=workout_date,
            title=title,
            notes=notes,
            entries=tuple(entries),
            created_at=now_iso,
            is_completed=is_completed,
        )

        with connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO workouts (workout_date, title, notes, is_completed, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    validated.workout_date.isoformat(),
                    validated.title,
                    validated.notes,
                    1 if validated.is_completed else 0,
                    validated.created_at,
                ),
            )
            workout_id = int(cursor.lastrowid)
            saved_entries = self._insert_entries(conn, workout_id, validated.entries)
            conn.commit()

        return Workout(
            id=workout_id,
            workout_date=validated.workout_date,
            title=validated.title,
            notes=validated.notes,
            entries=saved_entries,
            created_at=validated.created_at,
            is_completed=validated.is_completed,
        )

    def update_workout(
        self,
        workout_id: int,
        workout_date: date,
        title: str,
        notes: str,
        entries: Sequence[WorkoutEntry],
        *,
        is_completed: bool | None = None,
    ) -> Workout:
        """Обновляет тренировку и заменяет список её подходов."""
        existing = self.get_workout(workout_id)
        if existing is None:
            raise KeyError(f"Тренировка с id={workout_id} не найдена.")

        final_completed = existing.is_completed if is_completed is None else is_completed
        validated = Workout(
            id=workout_id,
            workout_date=workout_date,
            title=title,
            notes=notes,
            entries=tuple(entries),
            created_at=existing.created_at,
            is_completed=final_completed,
        )

        with connect(self.db_path) as conn:
            conn.execute(
                """
                UPDATE workouts
                SET workout_date = ?, title = ?, notes = ?, is_completed = ?
                WHERE id = ?
                """,
                (
                    validated.workout_date.isoformat(),
                    validated.title,
                    validated.notes,
                    1 if validated.is_completed else 0,
                    workout_id,
                ),
            )
            conn.execute("DELETE FROM workout_entries WHERE workout_id = ?", (workout_id,))
            saved_entries = self._insert_entries(conn, workout_id, validated.entries)
            conn.commit()

        return Workout(
            id=workout_id,
            workout_date=validated.workout_date,
            title=validated.title,
            notes=validated.notes,
            entries=saved_entries,
            created_at=validated.created_at,
            is_completed=validated.is_completed,
        )

    def set_workout_completed(self, workout_id: int, is_completed: bool) -> Workout:
        """Переключает отметку выполнения тренировки в один клик."""
        existing = self.get_workout(workout_id)
        if existing is None:
            raise KeyError(f"Тренировка с id={workout_id} не найдена.")

        with connect(self.db_path) as conn:
            conn.execute(
                "UPDATE workouts SET is_completed = ? WHERE id = ?",
                (1 if is_completed else 0, workout_id),
            )
            conn.commit()

        return Workout(
            id=existing.id,
            workout_date=existing.workout_date,
            title=existing.title,
            notes=existing.notes,
            entries=existing.entries,
            created_at=existing.created_at,
            is_completed=bool(is_completed),
        )

    def delete_workout(self, workout_id: int) -> bool:
        """Удаляет тренировку и каскадно её подходы."""
        with connect(self.db_path) as conn:
            cursor = conn.execute("DELETE FROM workouts WHERE id = ?", (workout_id,))
            conn.commit()
            return cursor.rowcount > 0

    def get_workout(self, workout_id: int) -> Workout | None:
        """Загружает тренировку по ID со всеми подходами."""
        with connect(self.db_path) as conn:
            row = conn.execute("SELECT * FROM workouts WHERE id = ?", (workout_id,)).fetchone()
            if row is None:
                return None
            entry_rows = conn.execute(
                "SELECT * FROM workout_entries WHERE workout_id = ? ORDER BY id ASC",
                (workout_id,),
            ).fetchall()

        return Workout(
            id=int(row["id"]),
            workout_date=date.fromisoformat(str(row["workout_date"])),
            title=str(row["title"]),
            notes=str(row["notes"]),
            entries=tuple(_row_to_entry(e) for e in entry_rows),
            created_at=str(row["created_at"]),
            is_completed=bool(row["is_completed"]),
        )

    def list_workouts(
        self,
        *,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[Workout]:
        """Возвращает тренировки за указанный диапазон дат (по убыванию даты)."""
        query = "SELECT * FROM workouts WHERE 1 = 1"
        params: list[object] = []
        if start_date is not None:
            query += " AND workout_date >= ?"
            params.append(start_date.isoformat())
        if end_date is not None:
            query += " AND workout_date <= ?"
            params.append(end_date.isoformat())
        query += " ORDER BY workout_date DESC, id DESC"

        with connect(self.db_path) as conn:
            workout_rows = conn.execute(query, params).fetchall()
            if not workout_rows:
                return []

            workout_ids = [int(r["id"]) for r in workout_rows]
            placeholders = ",".join("?" for _ in workout_ids)
            entry_rows = conn.execute(
                f"SELECT * FROM workout_entries WHERE workout_id IN ({placeholders}) ORDER BY id ASC",
                workout_ids,
            ).fetchall()

        entries_by_workout: dict[int, list[WorkoutEntry]] = {}
        for erow in entry_rows:
            entry = _row_to_entry(erow)
            entries_by_workout.setdefault(int(erow["workout_id"]), []).append(entry)

        result: list[Workout] = []
        for wrow in workout_rows:
            wid = int(wrow["id"])
            result.append(
                Workout(
                    id=wid,
                    workout_date=date.fromisoformat(str(wrow["workout_date"])),
                    title=str(wrow["title"]),
                    notes=str(wrow["notes"]),
                    entries=tuple(entries_by_workout.get(wid, ())),
                    created_at=str(wrow["created_at"]),
                    is_completed=bool(wrow["is_completed"]),
                )
            )
        return result

    def _insert_entries(
        self,
        conn: sqlite3.Connection,
        workout_id: int,
        entries: Sequence[WorkoutEntry],
    ) -> tuple[WorkoutEntry, ...]:
        saved: list[WorkoutEntry] = []
        for entry in entries:
            cursor = conn.execute(
                """
                INSERT INTO workout_entries (
                    workout_id, exercise_id, exercise_name, muscle_group,
                    kcal_per_min, sets_count, reps, weight_kg, duration_min
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    workout_id,
                    entry.exercise_id,
                    entry.exercise_name,
                    entry.muscle_group,
                    entry.kcal_per_min,
                    entry.sets_count,
                    entry.reps,
                    entry.weight_kg,
                    entry.duration_min,
                ),
            )
            saved.append(
                WorkoutEntry(
                    id=int(cursor.lastrowid),
                    workout_id=workout_id,
                    exercise_id=entry.exercise_id,
                    exercise_name=entry.exercise_name,
                    muscle_group=entry.muscle_group,
                    kcal_per_min=entry.kcal_per_min,
                    sets_count=entry.sets_count,
                    reps=entry.reps,
                    weight_kg=entry.weight_kg,
                    duration_min=entry.duration_min,
                )
            )
        return tuple(saved)

    # -------------------- Профиль и цель пользователя (FR-04) --------------------

    def get_profile(self) -> UserProfile:
        """Загружает профиль и выбранную цель пользователя."""
        with connect(self.db_path) as conn:
            row = conn.execute("SELECT * FROM user_profile WHERE id = 1").fetchone()
        if row is None:
            return UserProfile()
        return UserProfile(
            sex=Sex(row["sex"]),
            age=int(row["age"]),
            height_cm=float(row["height_cm"]),
            weight_kg=float(row["weight_kg"]),
            activity_level=ActivityLevel(row["activity_level"]),
            goal=GoalType(row["goal"]),
        )

    def save_profile(self, profile: UserProfile) -> UserProfile:
        """Сохраняет параметры и цель пользователя."""
        now_iso = datetime.now().isoformat(timespec="seconds")
        with connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO user_profile (
                    id, sex, age, height_cm, weight_kg, activity_level, goal, updated_at
                )
                VALUES (1, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    sex = excluded.sex,
                    age = excluded.age,
                    height_cm = excluded.height_cm,
                    weight_kg = excluded.weight_kg,
                    activity_level = excluded.activity_level,
                    goal = excluded.goal,
                    updated_at = excluded.updated_at
                """,
                (
                    profile.sex.value,
                    profile.age,
                    profile.height_cm,
                    profile.weight_kg,
                    profile.activity_level.value,
                    profile.goal.value,
                    now_iso,
                ),
            )
            conn.commit()
        return profile

    # -------------------- Демо-данные для быстрой презентации --------------------

    def seed_demo_workouts(self, reference_date: date | None = None) -> int:
        """Добавляет набор демонстрационных тренировок за последние 14 дней."""
        today = reference_date or date.today()
        exercises_by_name = {ex.name: ex for ex in self.list_exercises()}

        def make_entry(
            ex_name: str,
            fallback_group: str,
            fallback_kcal: float,
            sets_count: int,
            reps: int,
            weight_kg: float,
            duration_min: float,
        ) -> WorkoutEntry:
            ex = exercises_by_name.get(ex_name)
            return WorkoutEntry(
                id=None,
                workout_id=None,
                exercise_id=ex.id if ex else None,
                exercise_name=ex.name if ex else ex_name,
                muscle_group=ex.muscle_group if ex else fallback_group,
                kcal_per_min=ex.kcal_per_min if ex else fallback_kcal,
                sets_count=sets_count,
                reps=reps,
                weight_kg=weight_kg,
                duration_min=duration_min,
            )

        plan = [
            (
                today - timedelta(days=13),
                "Грудь и трицепс",
                "Базовая жимовая тренировка",
                True,
                [
                    make_entry("Жим штанги лёжа", "Грудь", 6.5, 4, 10, 60.0, 20.0),
                    make_entry("Разводка гантелей лёжа", "Грудь", 5.2, 3, 12, 14.0, 12.0),
                    make_entry("Французский жим", "Руки", 4.6, 3, 12, 25.0, 12.0),
                ],
            ),
            (
                today - timedelta(days=11),
                "Кардио и пресс",
                "Интервальная сессия",
                True,
                [
                    make_entry("Бег на дорожке", "Кардио", 10.5, 1, 0, 0.0, 25.0),
                    make_entry("Скручивания на пресс", "Пресс", 5.5, 4, 20, 0.0, 10.0),
                    make_entry("Планка", "Пресс", 4.2, 3, 1, 0.0, 6.0),
                ],
            ),
            (
                today - timedelta(days=9),
                "Спина и бицепс",
                "Тяговый день",
                True,
                [
                    make_entry("Подтягивания на перекладине", "Спина", 8.0, 4, 8, 0.0, 15.0),
                    make_entry("Тяга штанги в наклоне", "Спина", 6.8, 4, 10, 50.0, 18.0),
                    make_entry("Подъём гантелей на бицепс", "Руки", 4.5, 3, 12, 12.0, 12.0),
                ],
            ),
            (
                today - timedelta(days=6),
                "День ног и плеч",
                "Силовая нагрузка на низ тела",
                True,
                [
                    make_entry("Приседания со штангой", "Ноги", 8.5, 4, 8, 75.0, 22.0),
                    make_entry("Выпады с гантелями", "Ноги", 7.2, 3, 12, 16.0, 14.0),
                    make_entry("Жим гантелей сидя", "Плечи", 6.0, 3, 10, 18.0, 12.0),
                ],
            ),
            (
                today - timedelta(days=4),
                "Функциональное кардио",
                "Высокий пульс",
                True,
                [
                    make_entry("Велотренажёр", "Кардио", 8.2, 1, 0, 0.0, 25.0),
                    make_entry("Бёрпи", "Всё тело", 11.0, 4, 15, 0.0, 12.0),
                ],
            ),
            (
                today - timedelta(days=2),
                "Верх тела (Грудь/Плечи)",
                "Умеренная интенсивность",
                True,
                [
                    make_entry("Отжимания от пола", "Грудь", 7.0, 4, 20, 0.0, 12.0),
                    make_entry("Махи гантелями в стороны", "Плечи", 4.8, 4, 15, 8.0, 12.0),
                    make_entry("Планка", "Пресс", 4.2, 3, 1, 0.0, 6.0),
                ],
            ),
            (
                today,
                "План на сегодня: Спина + Ноги",
                "Нажмите «Выполнена» после завершения тренировки",
                False,
                [
                    make_entry("Подтягивания на перекладине", "Спина", 8.0, 4, 10, 0.0, 14.0),
                    make_entry("Приседания со штангой", "Ноги", 8.5, 4, 10, 70.0, 20.0),
                    make_entry("Бег на дорожке", "Кардио", 10.5, 1, 0, 0.0, 15.0),
                ],
            ),
        ]

        for w_date, title, notes, completed, entries in plan:
            self.create_workout(w_date, title, notes, entries, is_completed=completed)
        return len(plan)
