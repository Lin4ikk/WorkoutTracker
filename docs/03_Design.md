# 03. Документ проектирования (Design)

## 1. Архитектура приложения

Проект разделён на 3 независимых слоя (`Presentation → Storage → Domain`), чтобы бизнес-расчёты не зависели от PySide6 и легко тестировались модульными тестами:

```mermaid
flowchart TD
    UI["UI-слой (src/ui/*): MainWindow, Tabs, Dialogs, Charts"] --> Storage["Слой хранения (src/storage/*): WorkoutRepository, SQLite"]
    UI --> Domain["Доменный слой (src/domain/*): Models, Calorie & Norm Calculations"]
    Storage --> Domain
    Storage --> DB[("SQLite: data/workouts.db")]
```

- **`src/domain/`** — неизменяемые датаклассы с валидацией (`Exercise`, `Workout`, `WorkoutEntry`, `UserProfile`) и чистые расчётные функции (`calculate_entry_calories`, `calculate_norm`, `build_period_analytics`).
- **`src/storage/`** — инициализация SQLite (`database.py`) и репозиторий (`WorkoutRepository`), инкапсулирующий транзакционное сохранение тренировок, поиск и демо-данные.
- **`src/ui/`** — интерфейс на `PySide6-Essentials`, включающий 4 вкладки, диалоги ввода и два кастомных виджета графиков (`DailyCaloriesChart`, `MuscleGroupChart`) на `QPainter`.

---

## 2. Схема базы данных (ER-диаграмма)

```mermaid
erDiagram
    EXERCISES ||--o{ WORKOUT_ENTRIES : "опциональная ссылка (SET NULL)"
    WORKOUTS ||--|{ WORKOUT_ENTRIES : "содержит подходы (CASCADE)"

    EXERCISES {
        INTEGER id PK
        TEXT name UK
        TEXT muscle_group
        REAL kcal_per_min
        TEXT created_at
    }

    WORKOUTS {
        INTEGER id PK
        TEXT workout_date
        TEXT title
        TEXT notes
        TEXT created_at
    }

    WORKOUT_ENTRIES {
        INTEGER id PK
        INTEGER workout_id FK
        INTEGER exercise_id FK
        TEXT exercise_name
        TEXT muscle_group
        REAL kcal_per_min
        INTEGER sets_count
        INTEGER reps
        REAL weight_kg
        REAL duration_min
    }

    USER_PROFILE {
        INTEGER id PK
        TEXT sex
        INTEGER age
        REAL height_cm
        REAL weight_kg
        TEXT activity_level
        TEXT goal
        TEXT updated_at
    }

    APP_META {
        TEXT key PK
        TEXT value
    }
```

### Важные проектные решения по БД
1. **Снимок упражнения в `workout_entries`:** при добавлении упражнения в тренировку копируются его `exercise_name`, `muscle_group` и `kcal_per_min`, а внешний ключ `exercise_id` имеет политику `ON DELETE SET NULL`. Благодаря этому редактирование или удаление упражнения в справочнике не меняет историю уже проведённых тренировок.
2. **Флаг `app_meta.seeded_defaults`:** гарантирует, что 16 базовых упражнений добавляются **один раз** при создании новой пустой БД, и удалённые пользователем упражнения не появятся повторно при перезапуске.

---

## 3. Алгоритмы и формулы расчёта

### 3.1. Расход калорий на тренировке
- Для каждой строки упражнения:
  `entry_kcal = round(duration_min * kcal_per_min, 1)`
- За всю тренировку:
  `total_kcal = round(sum(entry_kcal), 1)`

### 3.2. Норма калорий под цель (формула Миффлина — Сан-Жеора)
- **Мужчины:** `BMR = 10 × weight_kg + 6.25 × height_cm - 5 × age + 5`
- **Женщины:** `BMR = 10 × weight_kg + 6.25 × height_cm - 5 × age - 161`
- **Поддерживающий расход (TDEE):** `TDEE = BMR × activity_multiplier` (`1.2 / 1.375 / 1.55 / 1.725 / 1.9`)
- **Коррекция под цель:**
  - **Похудеть (`lose`):** `target = max(min_safe, TDEE - 400)`, недельный ориентир тренировок `1800 ккал/нед`
  - **Сохранить (`maintain`):** `target = TDEE`, недельный ориентир тренировок `1200 ккал/нед`
  - **Набрать (`gain`):** `target = TDEE + 350`, недельный ориентир тренировок `1400 ккал/нед`
  *(Где `min_safe` = `1200 ккал` для женщин и `1400 ккал` для мужчин.)*

---

## 4. Структура визуального интерфейса (4 вкладки)

```text
+---------------------------------------------------------------------------------+
| Дневник тренировок — Учёт тренировок и упражнений                               |
| [Файл] [Справка]                                                                |
+---------------------------------------------------------------------------------+
| [ Журнал и тренировка ] [ Справочник упражнений ] [ Цели и норма ] [ Графики ]  |
+---------------------------------------------------------------------------------+
| Период с: [..] по: [..] [7 дней] [30 дней] [Всё время]   [Демо] [+ Новая] ...   |
| +-------------+  +-------------+  +-------------+  +-------------+              |
| | Тренировок  |  | Подходов    |  | Время (мин) |  | Калории     |              |
| +-------------+  +-------------+  +-------------+  +-------------+              |
| [ Таблица тренировок: Дата | Название | Упр. | Подх. | Мин | Ккал ]             |
| ------------------------------------------------------------------------------- |
| [ Детали выбранной тренировки: Упражнение | Группа | Подх. | Повт. | Вес | Ккал]|
+---------------------------------------------------------------------------------+
| Статус-бар: Справочник: 16 упр. | Тренировок: 7 | Цель: ... | БД: ...           |
+---------------------------------------------------------------------------------+
```
