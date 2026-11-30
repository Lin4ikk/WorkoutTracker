# 09. Отчёт о тестировании (Test Execution Report)

## 1. Сводная информация о прогоне

| Параметр | Значение |
|---|---|
| **Продукт** | Дневник тренировок (Команда 5 — Учёт тренировок и упражнений) |
| **Дата прогона** | 30.11.2026 |
| **Окружение** | Windows, Python 3.14.2 (`.venv`), `PySide6-Essentials 6.12.0`, `pytest 9.2.0` |
| **Режим UI-тестов** | `QT_QPA_PLATFORM=offscreen` (плюс визуальная проверка рендера окон) |
| **Всего автотестов** | **12** |
| **Пройдено (`PASSED`)** | **12 (100%)** |
| **Провалено (`FAILED`)** | **0** |
| **Открытых критических/значительных багов** | **0** (все дефекты `BUG-01..BUG-05` закрыты и верифицированы) |

---

## 2. Результаты по тестовым модулям

| Модуль | Проверяемая область | Тестов | Статус |
|---|---|---|---|
| `tests/test_domain.py` | Валидация упражнений/подходов, формула расхода калорий, 3 цели (BMR/TDEE/безопасный минимум), аналитика периода с фильтрацией выполненных | 5 / 5 | **PASSED** |
| `tests/test_repository.py` | Чистая инициализация SQLite, однократный сидинг 16 базовых упражнений, CRUD, кириллический поиск, снимки истории, переключение отметки «Выполнена» | 4 / 4 | **PASSED** |
| `tests/test_ui_smoke.py` | Принудительная светлая палитра Qt, переключение всех 4 экранов, календарь и кнопка «Выполнена», диалоги CRUD, перерисовка графиков | 3 / 3 | **PASSED** |

---

## 3. Протокол автоматического запуска (`pytest -v`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\sokol\Downloads\Новая папка (11)\WorkoutTracker\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\sokol\Downloads\Новая папка (11)\WorkoutTracker
collecting ... collected 12 items

tests/test_domain.py::test_exercise_validation PASSED                    [  8%]
tests/test_domain.py::test_workout_entry_and_workout_calories PASSED     [ 16%]
tests/test_domain.py::test_calculate_norm_for_three_goals PASSED         [ 25%]
tests/test_domain.py::test_calculate_norm_female_safe_floor PASSED       [ 33%]
tests/test_domain.py::test_build_period_analytics PASSED                 [ 41%]
tests/test_repository.py::test_clean_db_initialization_seeds_defaults_once PASSED [ 50%]
tests/test_repository.py::test_exercise_crud_and_filters PASSED          [ 58%]
tests/test_repository.py::test_workout_crud_period_filter_and_snapshot_preservation PASSED [ 66%]
tests/test_repository.py::test_profile_persistence_and_demo_seed PASSED  [ 75%]
tests/test_ui_smoke.py::test_theme_enforces_high_contrast_light_palette PASSED [ 83%]
tests/test_ui_smoke.py::test_main_window_calendar_cards_and_charts_render PASSED [ 91%]
tests/test_ui_smoke.py::test_dialogs_flow PASSED                         [100%]

============================= 12 passed in 1.49s ==============================
```

---

## 4. Покрытие обязательных требований и тест-кейсов

| Требование SRS | Тест-кейсы | Статус ручной проверки | Статус автотестов |
|---|---|---|---|
| **FR-01** Справочник упражнений (CRUD) | `TC-01`, `TC-02`, `TC-03` | Pass | Pass |
| **FR-02** Создание тренировки с подходами | `TC-04`, `TC-05` | Pass | Pass |
| **FR-03** Расчёт расхода калорий и снимки | `TC-05`, `TC-06` | Pass | Pass |
| **FR-04** Три цели (похудеть / сохранить / набрать) и норма | `TC-07`, `TC-08` | Pass | Pass |
| **FR-05** Календарь, журнал за период и отметка выполнения | `TC-09` | Pass | Pass |
| **FR-06** Графики по дням и группам мышц | `TC-10`, `TC-11` | Pass | Pass |
| **FR-07** Редактирование и удаление записей | `TC-12`, `TC-13`, `TC-14` | Pass | Pass |

---

## 5. Проверка чистого запуска

- При отсутствии файла `data/workouts.db` запуск `.\.venv\Scripts\python.exe main.py` автоматически создаёт папку `data/`, таблицы SQLite, профиль пользователя и 16 базовых упражнений.
- Все 14 ручных тест-кейсов и 12 автотестов пройдены; проект готов к демонстрации на чистом запуске.
