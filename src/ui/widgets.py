"""Общие вспомогательные виджеты, цветные бейджи таблиц и утилиты дат."""

from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate, QModelIndex, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QLabel,
    QStyle,
    QStyleOptionViewItem,
    QStyledItemDelegate,
    QTableWidget,
    QVBoxLayout,
)

from .icons import make_nav_icon

_ACCENT_STYLES: dict[str, tuple[str, str, str]] = {
    "Blue": ("#2563EB", "#EFF6FF", "journal"),
    "Green": ("#059669", "#ECFDF5", "flame"),
    "Purple": ("#7C3AED", "#F5F3FF", "exercises"),
    "Amber": ("#D97706", "#FFFBEB", "clock"),
}

_MUSCLE_BADGE_COLORS: dict[str, tuple[str, str]] = {
    "Грудь": ("#DBEAFE", "#1E40AF"),
    "Спина": ("#FEF3C7", "#92400E"),
    "Ноги": ("#EDE9FE", "#5B21B6"),
    "Плечи": ("#E0F2FE", "#075985"),
    "Руки": ("#FCE7F3", "#9D174D"),
    "Пресс": ("#FFEDD5", "#9A3412"),
    "Кардио": ("#DCFCE7", "#166534"),
    "Всё тело": ("#E0E7FF", "#3730A3"),
}


class MuscleBadgeDelegate(QStyledItemDelegate):
    """Отрисовывает группу мышц в ячейке таблицы в виде цветного округлого бейджа."""

    def paint(
        self,
        painter: QPainter,
        option: QStyleOptionViewItem,
        index: QModelIndex,
    ) -> None:
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if option.state & QStyle.StateFlag.State_Selected:
            painter.fillRect(option.rect, QColor("#DBEAFE"))
        elif index.row() % 2 == 1:
            painter.fillRect(option.rect, QColor("#F8FAFC"))
        else:
            painter.fillRect(option.rect, QColor("#FFFFFF"))

        text = str(index.data(Qt.ItemDataRole.DisplayRole) or "")
        bg_hex, fg_hex = _MUSCLE_BADGE_COLORS.get(text, ("#F1F5F9", "#334155"))

        font = QFont(option.font)
        font.setPointSize(9)
        font.setWeight(QFont.Weight.DemiBold)
        painter.setFont(font)

        metrics = painter.fontMetrics()
        pill_w = min(option.rect.width() - 12, metrics.horizontalAdvance(text) + 22)
        pill_h = 24
        pill_rect = QRectF(
            option.rect.center().x() - pill_w / 2.0,
            option.rect.center().y() - pill_h / 2.0,
            pill_w,
            pill_h,
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(bg_hex))
        painter.drawRoundedRect(pill_rect, 12.0, 12.0)

        painter.setPen(QColor(fg_hex))
        painter.drawText(pill_rect, Qt.AlignmentFlag.AlignCenter, text)
        painter.restore()

    def sizeHint(self, option: QStyleOptionViewItem, index: QModelIndex) -> QSize:
        base = super().sizeHint(option, index)
        return QSize(max(base.width() + 24, 115), max(base.height(), 38))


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
    icon_kind: str | None = None,
) -> tuple[QFrame, QLabel]:
    """Создаёт современную KPI-карточку с цветной иконкой в мягком бейдже."""
    fg_hex, bg_hex, default_icon = _ACCENT_STYLES.get(accent, ("#2563EB", "#EFF6FF", "journal"))
    kind = icon_kind or default_icon

    card = QFrame()
    card.setObjectName("KpiCard")
    outer = QHBoxLayout(card)
    outer.setContentsMargins(14, 12, 14, 12)
    outer.setSpacing(12)

    icon_box = QLabel()
    icon_box.setFixedSize(40, 40)
    icon_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
    icon_box.setStyleSheet(
        f"background-color: {bg_hex}; border-radius: 10px; border: none;"
    )
    icon_box.setPixmap(make_nav_icon(kind, color=fg_hex, size=22).pixmap(22, 22))

    content = QVBoxLayout()
    content.setContentsMargins(0, 0, 0, 0)
    content.setSpacing(2)

    title_label = QLabel(title)
    title_label.setObjectName("KpiTitle")

    value_label = QLabel(initial_value)
    value_label.setObjectName("KpiValue")

    content.addWidget(title_label)
    content.addWidget(value_label)

    outer.addWidget(icon_box)
    outer.addLayout(content, stretch=1)
    return card, value_label


def style_table(table: QTableWidget) -> None:
    """Единая настройка аккуратных таблиц с комфортными строками."""
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setAlternatingRowColors(True)
    table.setShowGrid(False)
    v_header = table.verticalHeader()
    v_header.setVisible(False)
    v_header.setDefaultSectionSize(42)
    h_header = table.horizontalHeader()
    h_header.setHighlightSections(False)
    h_header.setMinimumSectionSize(95)
