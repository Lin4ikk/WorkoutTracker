"""Общие вспомогательные виджеты, настройка таблиц и функции дат."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QLabel,
    QTableWidget,
    QVBoxLayout,
)

_ACCENT_COLORS: dict[str, str] = {
    "Blue": "#2563EB",
    "Green": "#059669",
    "Purple": "#7C3AED",
    "Amber": "#D97706",
}


def to_qdate(value: date) -> QDate:
    """Преобразует `datetime.date` в `QDate`."""
    return QDate(value.year, value.month, value.day)


def from_qdate(value: QDate) -> date:
    """Преобразует `QDate` в `datetime.date`."""
    return date(value.year(), value.month(), value.day())


def create_kpi_card(
    title: str,
    initial_value: str = "0",
    *,
    accent: str = "Blue",
) -> tuple[QFrame, QLabel]:
    """Создаёт KPI-карточку с ровной рамкой и аккуратной цветной полосой внутри."""
    card = QFrame()
    card.setObjectName("KpiCard")
    outer = QHBoxLayout(card)
    outer.setContentsMargins(10, 10, 14, 10)
    outer.setSpacing(12)

    accent_bar = QFrame()
    accent_bar.setFixedWidth(4)
    color = _ACCENT_COLORS.get(accent, "#2563EB")
    accent_bar.setStyleSheet(f"background-color: {color}; border-radius: 2px; border: none;")

    content = QVBoxLayout()
    content.setContentsMargins(0, 2, 0, 2)
    content.setSpacing(3)

    title_label = QLabel(title)
    title_label.setObjectName("KpiTitle")

    value_label = QLabel(initial_value)
    value_label.setObjectName("KpiValue")

    content.addWidget(title_label)
    content.addWidget(value_label)

    outer.addWidget(accent_bar)
    outer.addLayout(content, stretch=1)
    return card, value_label


def style_table(table: QTableWidget) -> None:
    """Единая настройка аккуратных таблиц без чёрных углов и тесных строк."""
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setAlternatingRowColors(True)
    table.setShowGrid(False)
    v_header = table.verticalHeader()
    v_header.setVisible(False)
    v_header.setDefaultSectionSize(38)
    h_header = table.horizontalHeader()
    h_header.setHighlightSections(False)
    h_header.setMinimumSectionSize(95)
