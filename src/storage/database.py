"""Инициализация подключения и схемы SQLite."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import sqlite3
import sys
from typing import Iterator

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS exercises (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL COLLATE NOCASE UNIQUE,
    muscle_group TEXT NOT NULL,
    kcal_per_min REAL NOT NULL CHECK(kcal_per_min > 0),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS workouts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    workout_date TEXT NOT NULL,
    title TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    is_completed INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS workout_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    workout_id INTEGER NOT NULL,
    exercise_id INTEGER,
    exercise_name TEXT NOT NULL,
    muscle_group TEXT NOT NULL,
    kcal_per_min REAL NOT NULL CHECK(kcal_per_min > 0),
    sets_count INTEGER NOT NULL CHECK(sets_count >= 1),
    reps INTEGER NOT NULL CHECK(reps >= 0),
    weight_kg REAL NOT NULL CHECK(weight_kg >= 0),
    duration_min REAL NOT NULL CHECK(duration_min > 0),
    FOREIGN KEY(workout_id) REFERENCES workouts(id) ON DELETE CASCADE,
    FOREIGN KEY(exercise_id) REFERENCES exercises(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS user_profile (
    id INTEGER PRIMARY KEY CHECK(id = 1),
    sex TEXT NOT NULL,
    age INTEGER NOT NULL,
    height_cm REAL NOT NULL,
    weight_kg REAL NOT NULL,
    activity_level TEXT NOT NULL,
    goal TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS app_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_workouts_date ON workouts(workout_date);
CREATE INDEX IF NOT EXISTS idx_entries_workout ON workout_entries(workout_id);
"""


def get_default_db_path() -> Path:
    """Возвращает путь к БД: рядом с .exe при сборке PyInstaller или в папке проекта."""
    if getattr(sys, "frozen", False):
        base_dir = Path(sys.executable).resolve().parent
    else:
        base_dir = Path(__file__).resolve().parents[2]
    return base_dir / "data" / "workouts.db"


@contextmanager
def connect(db_path: Path | str) -> Iterator[sqlite3.Connection]:
    """Открывает соединение с SQLite, управляет транзакцией и гарантированно закрывает его."""
    path_str = str(db_path)
    if path_str != ":memory:":
        Path(path_str).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path_str)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | str) -> None:
    """Создаёт таблицы и индексы базы данных при первом запуске."""
    with connect(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        cols = {row["name"] for row in conn.execute("PRAGMA table_info(workouts)").fetchall()}
        if "is_completed" not in cols:
            conn.execute("ALTER TABLE workouts ADD COLUMN is_completed INTEGER NOT NULL DEFAULT 1")
