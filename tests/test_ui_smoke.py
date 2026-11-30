"""UI smoke-тесты календаря, карточек тренировок, отметки выполнения и графиков (offscreen)."""

from __future__ import annotations

from datetime import date
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QApplication

from src.domain.models import GoalType
from src.storage.repository import WorkoutRepository
from src.ui.main_window import MainWindow
from src.ui.styles import apply_app_theme


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    apply_app_theme(app)
    return app


def test_theme_enforces_high_contrast_light_palette(qapp: QApplication) -> None:
    palette = qapp.palette()
    assert palette.color(QPalette.ColorRole.WindowText).name().lower() == "#0f172a"
    assert palette.color(QPalette.ColorRole.Text).name().lower() == "#0f172a"
    assert palette.color(QPalette.ColorRole.Base).name().lower() == "#ffffff"


def test_main_window_calendar_cards_and_charts_render(qapp: QApplication, tmp_path: Path) -> None:
    repo = WorkoutRepository(tmp_path / "ui_smoke.db")
    window = MainWindow(repo)
    window.resize(1240, 810)
    window.show()
    qapp.processEvents()

    for idx in range(4):
        window.switch_page(idx)
        qapp.processEvents()
        assert window._stack.currentIndex() == idx

    window.switch_page(0)
    assert window._exercises_tab._table.rowCount() == 16
    assert len(window._journal_tab._cards) == 0

    # Отрисовка пустых графиков не падает
    assert not window._analytics_tab._daily_chart.grab().isNull()
    assert not window._analytics_tab._muscle_chart.grab().isNull()

    # Загружаем демо-тренировки (6 выполненных + 1 запланированная на сегодня)
    repo.seed_demo_workouts()
    window._journal_tab.refresh()
    window._on_data_updated()
    qapp.processEvents()

    assert len(window._journal_tab._cards) == 7
    assert window._analytics_tab._muscle_table.rowCount() >= 5

    # Отмечаем сегодняшнюю запланированную тренировку как «Выполнена» в один клик
    today = date.today()
    window._journal_tab._calendar.select_date(today)
    qapp.processEvents()
    assert len(window._journal_tab._cards) == 1
    today_card = window._journal_tab._cards[0]
    assert today_card._workout.is_completed is False
    today_card.complete_btn.click()
    qapp.processEvents()

    updated_today = [w for w in repo.list_workouts(start_date=today, end_date=today)]
    assert len(updated_today) == 1 and updated_today[0].is_completed is True

    # Перерисовка графиков с реальными данными
    assert not window._analytics_tab._daily_chart.grab().isNull()
    assert not window._analytics_tab._muscle_chart.grab().isNull()

    # Переключение цели и сохранение
    window._goals_tab._goal_radios[GoalType.GAIN].setChecked(True)
    window._goals_tab._save_profile()
    qapp.processEvents()
    assert repo.get_profile().goal == GoalType.GAIN
    assert "Набрать" in window._goals_tab._delta_label.text()

    # Поиск в справочнике упражнений (нижний регистр кириллицы)
    window._exercises_tab._search_edit.setText("жим")
    qapp.processEvents()
    assert window._exercises_tab._table.rowCount() >= 2

    window.close()


def test_dialogs_flow(qapp: QApplication, tmp_path: Path) -> None:
    from src.ui.exercise_dialog import ExerciseDialog
    from src.ui.workout_dialog import WorkoutDialog

    repo = WorkoutRepository(tmp_path / "dialogs.db")
    ex_dlg = ExerciseDialog()
    ex_dlg._name_edit.setText("Выход силой")
    ex_dlg._kcal_spin.setValue(9.0)
    ex_dlg._on_accept()
    assert ex_dlg.result() == ExerciseDialog.DialogCode.Accepted
    name, group, kcal = ex_dlg.values()
    created_ex = repo.create_exercise(name, group, kcal)

    w_dlg = WorkoutDialog(exercises=repo.list_exercises())
    w_dlg._title_edit.setText("Утренняя база")
    w_dlg._completed_check.setChecked(False)
    w_dlg._sets_spin.setValue(4)
    w_dlg._reps_spin.setValue(10)
    w_dlg._duration_spin.setValue(15.0)
    w_dlg._add_entry()
    w_dlg._on_accept()
    assert w_dlg.result() == WorkoutDialog.DialogCode.Accepted

    w_date, title, notes, entries, is_completed = w_dlg.values()
    saved = repo.create_workout(w_date, title, notes, entries, is_completed=is_completed)
    assert saved.title == "Утренняя база"
    assert saved.total_sets == 4
    assert saved.is_completed is False
    assert created_ex.name == "Выход силой"
