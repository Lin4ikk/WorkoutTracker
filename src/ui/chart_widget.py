"""Виджеты графиков на базе QPainter для анализа тренировок по дням и группам мышц."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QMouseEvent, QPainter, QPen
from PySide6.QtWidgets import QToolTip, QWidget

from src.domain.models import DailyCaloriesPoint, MuscleGroupStats

_PALETTE: tuple[str, ...] = (
    "#2563EB",
    "#10B981",
    "#F59E0B",
    "#8B5CF6",
    "#EC4899",
    "#06B6D4",
    "#6366F1",
    "#EA580C",
)


class DailyCaloriesChart(QWidget):
    """Столбчатая диаграмма расхода калорий по дням за выбранный период."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._points: tuple[DailyCaloriesPoint, ...] = ()
        self._bar_rects: list[tuple[QRectF, DailyCaloriesPoint]] = []
        self._hovered_index: int = -1
        self.setMinimumHeight(255)
        self.setMouseTracking(True)

    def set_data(self, points: tuple[DailyCaloriesPoint, ...]) -> None:
        """Обновляет точки графика и перерисовывает виджет."""
        self._points = points
        self._hovered_index = -1
        self.update()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        pos = QPointF(event.position())
        new_hover = -1
        for idx, (rect, point) in enumerate(self._bar_rects):
            hit_rect = QRectF(rect.x(), 32.0, rect.width(), max(rect.height(), self.height() - 72.0))
            if hit_rect.contains(pos):
                new_hover = idx
                tip = (
                    f"{point.day.strftime('%d.%m.%Y')}\n"
                    f"Калории: {point.calories:.1f} ккал\n"
                    f"Время: {point.duration_min:.1f} мин\n"
                    f"Тренировок: {point.workouts_count}"
                )
                QToolTip.showText(event.globalPosition().toPoint(), tip, self)
                break
        if new_hover == -1:
            QToolTip.hideText()
        if new_hover != self._hovered_index:
            self._hovered_index = new_hover
            self.update()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event: object) -> None:  # noqa: N802
        self._hovered_index = -1
        self.update()
        super().leaveEvent(event)  # type: ignore[arg-type]

    def paintEvent(self, event: object) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = float(self.width())
        h = float(self.height())
        painter.fillRect(self.rect(), QColor("#FFFFFF"))

        title_font = QFont("Segoe UI", 10, QFont.Weight.Bold)
        label_font = QFont("Segoe UI", 8)

        painter.setFont(title_font)
        painter.setPen(QColor("#0F172A"))
        painter.drawText(QRectF(14, 8, w - 28, 24), Qt.AlignmentFlag.AlignLeft, "Расход калорий по дням")

        self._bar_rects = []
        if not self._points or all(p.calories <= 0 for p in self._points):
            painter.setFont(QFont("Segoe UI", 10))
            painter.setPen(QColor("#64748B"))
            painter.drawText(
                QRectF(16, 40, w - 32, h - 56),
                Qt.AlignmentFlag.AlignCenter,
                "Нет данных о тренировках за выбранный период",
            )
            return

        left_pad = 54.0
        right_pad = 18.0
        top_pad = 44.0
        bottom_pad = 38.0
        plot_w = max(40.0, w - left_pad - right_pad)
        plot_h = max(40.0, h - top_pad - bottom_pad)

        max_kcal = max(p.calories for p in self._points)
        nice_max = max(100.0, ((int(max_kcal) // 100) + 1) * 100.0)

        painter.setFont(label_font)
        grid_steps = 4
        for i in range(grid_steps + 1):
            frac = i / grid_steps
            y = top_pad + plot_h * (1.0 - frac)
            pen = QPen(
                QColor("#CBD5E1" if i == 0 else "#E2E8F0"),
                1,
                Qt.PenStyle.SolidLine if i == 0 else Qt.PenStyle.DashLine,
            )
            painter.setPen(pen)
            painter.drawLine(QPointF(left_pad, y), QPointF(left_pad + plot_w, y))

            val = int(round(nice_max * frac))
            painter.setPen(QColor("#64748B"))
            painter.drawText(
                QRectF(4, y - 9, left_pad - 10, 18),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                f"{val}",
            )

        count = len(self._points)
        slot_w = plot_w / count
        bar_w = max(6.0, min(34.0, slot_w * 0.62))
        label_step = max(1, (count + 8) // 9)

        for idx, point in enumerate(self._points):
            x_center = left_pad + slot_w * (idx + 0.5)
            bar_h = (point.calories / nice_max) * plot_h if point.calories > 0 else 0.0
            bar_rect = QRectF(x_center - bar_w / 2.0, top_pad + plot_h - bar_h, bar_w, bar_h)
            self._bar_rects.append((bar_rect, point))

            if point.calories > 0:
                grad = QLinearGradient(bar_rect.topLeft(), bar_rect.bottomLeft())
                if idx == self._hovered_index:
                    grad.setColorAt(0.0, QColor("#1D4ED8"))
                    grad.setColorAt(1.0, QColor("#3B82F6"))
                else:
                    grad.setColorAt(0.0, QColor("#2563EB"))
                    grad.setColorAt(1.0, QColor("#60A5FA"))
                painter.setBrush(grad)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawRoundedRect(bar_rect, 5.0, 5.0)

                if slot_w >= 26.0 or idx == self._hovered_index:
                    painter.setPen(QColor("#0F172A"))
                    painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                    painter.drawText(
                        QRectF(x_center - max(slot_w / 2.0, 22.0), bar_rect.y() - 18, max(slot_w, 44.0), 16),
                        Qt.AlignmentFlag.AlignCenter,
                        f"{int(round(point.calories))}",
                    )

            if idx % label_step == 0 or idx == count - 1:
                painter.setPen(QColor("#64748B"))
                painter.setFont(label_font)
                painter.drawText(
                    QRectF(x_center - 24, top_pad + plot_h + 6, 48, 22),
                    Qt.AlignmentFlag.AlignCenter,
                    point.day.strftime("%d.%m"),
                )


class MuscleGroupChart(QWidget):
    """Горизонтальная диаграмма расхода калорий по группам мышц."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._stats: tuple[MuscleGroupStats, ...] = ()
        self._row_rects: list[tuple[QRectF, MuscleGroupStats]] = []
        self._hovered_index: int = -1
        self.setMinimumHeight(255)
        self.setMouseTracking(True)

    def set_data(self, stats: tuple[MuscleGroupStats, ...]) -> None:
        """Обновляет статистику по группам мышц и перерисовывает график."""
        self._stats = stats
        self._hovered_index = -1
        self.update()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        pos = QPointF(event.position())
        new_hover = -1
        for idx, (rect, stat) in enumerate(self._row_rects):
            if rect.contains(pos):
                new_hover = idx
                tip = (
                    f"Группа: {stat.muscle_group}\n"
                    f"Калории: {stat.calories:.1f} ккал ({stat.share_percent:.1f}%)\n"
                    f"Подходов: {stat.total_sets}\n"
                    f"Время: {stat.duration_min:.1f} мин"
                )
                QToolTip.showText(event.globalPosition().toPoint(), tip, self)
                break
        if new_hover == -1:
            QToolTip.hideText()
        if new_hover != self._hovered_index:
            self._hovered_index = new_hover
            self.update()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event: object) -> None:  # noqa: N802
        self._hovered_index = -1
        self.update()
        super().leaveEvent(event)  # type: ignore[arg-type]

    def paintEvent(self, event: object) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = float(self.width())
        h = float(self.height())
        painter.fillRect(self.rect(), QColor("#FFFFFF"))

        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        painter.setPen(QColor("#0F172A"))
        painter.drawText(
            QRectF(14, 8, w - 28, 24),
            Qt.AlignmentFlag.AlignLeft,
            "Распределение по группам мышц",
        )

        self._row_rects = []
        if not self._stats:
            painter.setFont(QFont("Segoe UI", 10))
            painter.setPen(QColor("#64748B"))
            painter.drawText(
                QRectF(16, 40, w - 32, h - 56),
                Qt.AlignmentFlag.AlignCenter,
                "Нет данных по группам мышц за выбранный период",
            )
            return

        left_pad = 96.0
        right_pad = 158.0
        top_pad = 44.0
        bottom_pad = 16.0
        plot_w = max(50.0, w - left_pad - right_pad)
        plot_h = max(40.0, h - top_pad - bottom_pad)

        max_kcal = max(item.calories for item in self._stats) or 1.0
        row_h = min(34.0, plot_h / len(self._stats))
        bar_h = max(12.0, row_h * 0.54)

        for idx, stat in enumerate(self._stats):
            row_top = top_pad + idx * row_h
            row_rect = QRectF(8.0, row_top, w - 16.0, row_h)
            self._row_rects.append((row_rect, stat))

            if idx == self._hovered_index:
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor("#F8FAFC"))
                painter.drawRoundedRect(row_rect, 6.0, 6.0)

            painter.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
            painter.setPen(QColor("#1E293B"))
            painter.drawText(
                QRectF(12, row_top, left_pad - 18, row_h),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                stat.muscle_group,
            )

            bar_w = max(6.0, (stat.calories / max_kcal) * plot_w)
            bar_y = row_top + (row_h - bar_h) / 2.0
            bg_rect = QRectF(left_pad, bar_y, plot_w, bar_h)
            fg_rect = QRectF(left_pad, bar_y, bar_w, bar_h)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#F1F5F9"))
            painter.drawRoundedRect(bg_rect, bar_h / 2.0, bar_h / 2.0)

            color = QColor(_PALETTE[idx % len(_PALETTE)])
            painter.setBrush(color)
            painter.drawRoundedRect(fg_rect, bar_h / 2.0, bar_h / 2.0)

            painter.setFont(QFont("Segoe UI", 9))
            painter.setPen(QColor("#334155"))
            painter.drawText(
                QRectF(left_pad + plot_w + 10, row_top, right_pad - 14, row_h),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                f"{int(round(stat.calories))} ккал ({stat.share_percent:.0f}%)",
            )
