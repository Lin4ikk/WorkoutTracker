"""Общие вспомогательные виджеты и функции преобразования дат."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout


def to_qdate(value: date) -> QDate:
    """Преобразует `datetime.date` в `QDate`."""
    return QDate(value.year, value.month, value.day)


def from_qdate(value: QDate) -> date:
    """Преобразует `QDate` в `datetime.date`."""
    return date(value.year(), value.month(), value.day())


def create_kpi_card(title: str, initial_value: str = "0") -> tuple[QFrame, QLabel]:
    """Создаёт карточку с заголовком и крупным числовым значением."""
    card = QFrame()
    card.setObjectName("KpiCard")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(12, 10, 12, 10)
    layout.setSpacing(4)

    title_label = QLabel(title)
    title_label.setObjectName("KpiTitle")

    value_label = QLabel(initial_value)
    value_label.setObjectName("KpiValue")

    layout.addWidget(title_label)
    layout.addWidget(value_label)
    return card, value_label
