"""Минималистичные векторные иконки на QPainter без внешних ресурсов."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap


def _make_pixmap(size: int, color: str, draw_fn: object) -> QPixmap:
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor(color), 1.9, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    draw_fn(painter, float(size))  # type: ignore[operator]
    painter.end()
    return pixmap


def make_nav_icon(kind: str, color: str = "#475569", size: int = 20) -> QIcon:
    """Создаёт векторную иконку для навигации, карточек и кнопок."""

    def draw_calendar(p: QPainter, s: float) -> None:
        p.drawRoundedRect(QRectF(s * 0.16, s * 0.22, s * 0.68, s * 0.62), 2.5, 2.5)
        p.drawLine(QPointF(s * 0.16, s * 0.4), QPointF(s * 0.84, s * 0.4))
        p.drawLine(QPointF(s * 0.34, s * 0.13), QPointF(s * 0.34, s * 0.27))
        p.drawLine(QPointF(s * 0.66, s * 0.13), QPointF(s * 0.66, s * 0.27))

    def draw_journal(p: QPainter, s: float) -> None:
        p.drawRoundedRect(QRectF(s * 0.2, s * 0.14, s * 0.6, s * 0.72), 2.5, 2.5)
        p.drawLine(QPointF(s * 0.34, s * 0.36), QPointF(s * 0.66, s * 0.36))
        p.drawLine(QPointF(s * 0.34, s * 0.52), QPointF(s * 0.66, s * 0.52))
        p.drawLine(QPointF(s * 0.34, s * 0.68), QPointF(s * 0.54, s * 0.68))

    def draw_dumbbell(p: QPainter, s: float) -> None:
        p.drawLine(QPointF(s * 0.25, s * 0.5), QPointF(s * 0.75, s * 0.5))
        p.drawRoundedRect(QRectF(s * 0.14, s * 0.32, s * 0.12, s * 0.36), 1.5, 1.5)
        p.drawRoundedRect(QRectF(s * 0.74, s * 0.32, s * 0.12, s * 0.36), 1.5, 1.5)
        p.drawLine(QPointF(s * 0.31, s * 0.28), QPointF(s * 0.31, s * 0.72))
        p.drawLine(QPointF(s * 0.69, s * 0.28), QPointF(s * 0.69, s * 0.72))

    def draw_target(p: QPainter, s: float) -> None:
        c = QPointF(s * 0.5, s * 0.5)
        p.drawEllipse(c, s * 0.34, s * 0.34)
        p.drawEllipse(c, s * 0.19, s * 0.19)
        p.setBrush(QColor(color))
        p.drawEllipse(c, s * 0.05, s * 0.05)

    def draw_chart(p: QPainter, s: float) -> None:
        p.drawLine(QPointF(s * 0.18, s * 0.8), QPointF(s * 0.84, s * 0.8))
        p.drawRoundedRect(QRectF(s * 0.24, s * 0.52, s * 0.12, s * 0.28), 1.2, 1.2)
        p.drawRoundedRect(QRectF(s * 0.44, s * 0.32, s * 0.12, s * 0.48), 1.2, 1.2)
        p.drawRoundedRect(QRectF(s * 0.64, s * 0.42, s * 0.12, s * 0.38), 1.2, 1.2)

    def draw_flame(p: QPainter, s: float) -> None:
        p.drawEllipse(QPointF(s * 0.5, s * 0.56), s * 0.25, s * 0.28)
        p.drawLine(QPointF(s * 0.5, s * 0.16), QPointF(s * 0.36, s * 0.42))
        p.drawLine(QPointF(s * 0.5, s * 0.16), QPointF(s * 0.66, s * 0.42))

    def draw_clock(p: QPainter, s: float) -> None:
        p.drawEllipse(QPointF(s * 0.5, s * 0.5), s * 0.34, s * 0.34)
        p.drawLine(QPointF(s * 0.5, s * 0.5), QPointF(s * 0.5, s * 0.3))
        p.drawLine(QPointF(s * 0.5, s * 0.5), QPointF(s * 0.66, s * 0.56))

    def draw_check(p: QPainter, s: float) -> None:
        p.drawLine(QPointF(s * 0.22, s * 0.53), QPointF(s * 0.42, s * 0.72))
        p.drawLine(QPointF(s * 0.42, s * 0.72), QPointF(s * 0.78, s * 0.3))

    drawers = {
        "calendar": draw_calendar,
        "journal": draw_journal,
        "exercises": draw_dumbbell,
        "goals": draw_target,
        "analytics": draw_chart,
        "flame": draw_flame,
        "clock": draw_clock,
        "check": draw_check,
    }
    fn = drawers.get(kind, draw_journal)
    return QIcon(_make_pixmap(size, color, fn))
