"""Светлая интуитивная тема оформления (палитра + QSS) для Windows/Qt6."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication

APP_STYLESHEET = """
QWidget {
    color: #0F172A;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}

QMainWindow, QDialog, QMessageBox {
    background-color: #F3F6FA;
    color: #0F172A;
}

/* ---------- Верхняя навигационная панель ---------- */
QFrame#TopNavBar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
}

QLabel#BrandTitle {
    color: #0F172A;
    font-size: 16px;
    font-weight: 700;
}

QLabel#BrandSub {
    color: #64748B;
    font-size: 11px;
}

QFrame#NavPillBox {
    background-color: #F1F5F9;
    border-radius: 10px;
    padding: 3px;
}

QPushButton#TopNavBtn {
    background-color: transparent;
    color: #475569;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#TopNavBtn:hover {
    background-color: #E2E8F0;
    color: #0F172A;
}

QPushButton#TopNavBtn:checked {
    background-color: #FFFFFF;
    color: #1D4ED8;
    border: 1px solid #DBEAFE;
}

QLabel#GoalHeaderBadge {
    background-color: #EFF6FF;
    color: #1E40AF;
    border: 1px solid #BFDBFE;
    border-radius: 14px;
    padding: 5px 12px;
    font-size: 12px;
    font-weight: 700;
}

/* ---------- Меню и статус-бар ---------- */
QMenuBar {
    background-color: #FFFFFF;
    color: #0F172A;
    border-bottom: 1px solid #F1F5F9;
    padding: 2px 6px;
}

QMenuBar::item {
    background-color: transparent;
    color: #0F172A;
    padding: 5px 10px;
    border-radius: 6px;
}

QMenuBar::item:selected {
    background-color: #E2E8F0;
    color: #0F172A;
}

QMenu {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    padding: 4px;
}

QMenu::item {
    background-color: transparent;
    color: #0F172A;
    padding: 7px 18px;
    border-radius: 5px;
}

QMenu::item:selected {
    background-color: #DBEAFE;
    color: #1E3A8A;
}

QStatusBar {
    background-color: #FFFFFF;
    color: #64748B;
    border-top: 1px solid #E2E8F0;
    padding: 3px 12px;
    font-size: 12px;
}

/* ---------- Карточки и заголовки ---------- */
QLabel#PageTitle {
    color: #0F172A;
    font-size: 20px;
    font-weight: 700;
}

QLabel#PageSubtitle {
    color: #64748B;
    font-size: 12px;
}

QFrame#Card, QFrame#CalendarCard {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
}

QFrame#ToolbarCard {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
}

QFrame#KpiCard {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
}

QFrame#WorkoutCardDone {
    background-color: #FFFFFF;
    border: 1px solid #BBF7D0;
    border-radius: 14px;
}

QFrame#WorkoutCardPlanned {
    background-color: #FFFFFF;
    border: 1px solid #FDE68A;
    border-radius: 14px;
}

QFrame#GoalOptionCard {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
}

QFrame#GoalOptionCardSelected {
    background-color: #EFF6FF;
    border: 2px solid #2563EB;
    border-radius: 12px;
}

QLabel {
    color: #0F172A;
    background-color: transparent;
}

QLabel#MutedLabel {
    color: #64748B;
    font-size: 12px;
}

QLabel#KpiTitle {
    color: #64748B;
    font-size: 11px;
    font-weight: 600;
}

QLabel#KpiValue {
    color: #0F172A;
    font-size: 19px;
    font-weight: 700;
}

QLabel#SectionTitle {
    color: #0F172A;
    font-size: 15px;
    font-weight: 700;
}

QLabel#StatusDoneBadge {
    background-color: #DCFCE7;
    color: #166534;
    border-radius: 10px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#StatusPlannedBadge {
    background-color: #FEF3C7;
    color: #92400E;
    border-radius: 10px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
}

QLabel#MetricPill {
    background-color: #F1F5F9;
    color: #334155;
    border-radius: 8px;
    padding: 4px 10px;
    font-size: 12px;
    font-weight: 600;
}

QGroupBox {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    margin-top: 14px;
    padding: 14px 14px 12px 14px;
    font-weight: 700;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 14px;
    padding: 2px 8px;
    background-color: #FFFFFF;
    color: #1E293B;
}

QRadioButton {
    color: #0F172A;
    background-color: transparent;
    spacing: 8px;
    padding: 3px 2px;
    font-weight: 700;
}

QCheckBox {
    color: #334155;
    background-color: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 6px 12px;
    spacing: 8px;
    font-weight: 700;
}

QCheckBox:checked {
    background-color: #ECFDF5;
    border: 1px solid #10B981;
    color: #065F46;
}

QRadioButton::indicator {
    width: 16px;
    height: 16px;
    border-radius: 10px;
    border: 2px solid #94A3B8;
    background-color: #FFFFFF;
}

QRadioButton::indicator:hover {
    border-color: #2563EB;
}

QRadioButton::indicator:checked {
    width: 16px;
    height: 16px;
    border-radius: 10px;
    border: 2px solid #2563EB;
    background-color: qradialgradient(
        cx: 0.5, cy: 0.5, radius: 0.42, fx: 0.5, fy: 0.5,
        stop: 0 #2563EB, stop: 0.55 #2563EB, stop: 0.65 #FFFFFF, stop: 1 #FFFFFF
    );
}

/* ---------- Кнопки ---------- */
QPushButton {
    background-color: #F1F5F9;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 7px 14px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #E2E8F0;
    border-color: #94A3B8;
}

QPushButton:disabled {
    background-color: #F8FAFC;
    color: #94A3B8;
    border-color: #E2E8F0;
}

QPushButton#PrimaryButton {
    background-color: #2563EB;
    color: #FFFFFF;
    border: 1px solid #1D4ED8;
    padding: 8px 16px;
}

QPushButton#PrimaryButton:hover {
    background-color: #1D4ED8;
}

QPushButton#SuccessButton {
    background-color: #059669;
    color: #FFFFFF;
    border: 1px solid #047857;
}

QPushButton#SuccessButton:hover {
    background-color: #047857;
}

QPushButton#CompleteToggleDone {
    background-color: #10B981;
    color: #FFFFFF;
    border: 1px solid #059669;
    border-radius: 8px;
    padding: 6px 12px;
    font-weight: 700;
}

QPushButton#CompleteToggleDone:hover {
    background-color: #059669;
}

QPushButton#CompleteTogglePlanned {
    background-color: #FFFBEB;
    color: #B45309;
    border: 1px solid #F59E0B;
    border-radius: 8px;
    padding: 6px 12px;
    font-weight: 700;
}

QPushButton#CompleteTogglePlanned:hover {
    background-color: #10B981;
    color: #FFFFFF;
    border-color: #059669;
}

QPushButton#DangerButton {
    background-color: #FEF2F2;
    color: #B91C1C;
    border: 1px solid #FECACA;
}

QPushButton#DangerButton:hover {
    background-color: #DC2626;
    color: #FFFFFF;
    border: 1px solid #B91C1C;
}

QPushButton#PillButton {
    background-color: #F8FAFC;
    color: #334155;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 6px 12px;
    font-weight: 600;
}

QPushButton#PillButton:hover {
    background-color: #EFF6FF;
    color: #1D4ED8;
    border-color: #BFDBFE;
}

QPushButton#PillButton:checked {
    background-color: #2563EB;
    color: #FFFFFF;
    border-color: #1D4ED8;
}

/* ---------- Поля ввода ---------- */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QPlainTextEdit {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 6px 10px;
    min-height: 22px;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus {
    border: 2px solid #2563EB;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    selection-background-color: #DBEAFE;
    selection-color: #1E3A8A;
    outline: 0;
    padding: 4px;
}

QComboBox QAbstractItemView::item {
    min-height: 28px;
    padding: 4px 10px;
    color: #0F172A;
    background-color: #FFFFFF;
}

QComboBox QAbstractItemView::item:selected,
QComboBox QAbstractItemView::item:hover {
    background-color: #DBEAFE;
    color: #1E3A8A;
}

QCalendarWidget QWidget {
    background-color: #FFFFFF;
    color: #0F172A;
    alternate-background-color: #F8FAFC;
}

QCalendarWidget QAbstractItemView:enabled {
    background-color: #FFFFFF;
    color: #0F172A;
    selection-background-color: #2563EB;
    selection-color: #FFFFFF;
}

/* ---------- Таблицы и скролл ---------- */
QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F8FAFC;
    color: #0F172A;
    gridline-color: #E2E8F0;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    selection-background-color: #DBEAFE;
    selection-color: #0F172A;
    outline: 0;
}

QTableWidget::item {
    color: #0F172A;
    padding: 6px 10px;
    border-bottom: 1px solid #F1F5F9;
}

QTableWidget::item:selected {
    background-color: #DBEAFE;
    color: #0F172A;
}

QHeaderView::section {
    background-color: #F8FAFC;
    color: #475569;
    padding: 9px 10px;
    border: none;
    border-right: 1px solid #F1F5F9;
    border-bottom: 1px solid #E2E8F0;
    font-size: 12px;
    font-weight: 700;
}

QTableCornerButton::section {
    background-color: #F8FAFC;
    border: none;
    border-bottom: 1px solid #E2E8F0;
}

QScrollArea {
    background-color: transparent;
    border: none;
}

QScrollBar:vertical {
    background-color: #F1F5F9;
    width: 9px;
    border-radius: 4px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background-color: #CBD5E1;
    border-radius: 4px;
    min-height: 24px;
}

QScrollBar::handle:vertical:hover {
    background-color: #94A3B8;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QProgressBar {
    border: none;
    border-radius: 9px;
    background-color: #E2E8F0;
    color: #0F172A;
    text-align: center;
    font-weight: 700;
    min-height: 20px;
}

QProgressBar::chunk {
    background-color: qlineargradient(
        x1: 0, y1: 0, x2: 1, y2: 0,
        stop: 0 #10B981, stop: 1 #059669
    );
    border-radius: 9px;
}

QToolTip {
    background-color: #0F172A;
    color: #FFFFFF;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 12px;
}
"""


def build_light_palette() -> QPalette:
    """Создаёт явную светлую палитру Qt, независимую от тёмной темы Windows."""
    palette = QPalette()
    bg = QColor("#F3F6FA")
    surface = QColor("#FFFFFF")
    alt_surface = QColor("#F8FAFC")
    text = QColor("#0F172A")
    muted = QColor("#94A3B8")
    button = QColor("#F1F5F9")
    highlight = QColor("#2563EB")
    highlight_soft = QColor("#DBEAFE")

    for group in (QPalette.ColorGroup.Active, QPalette.ColorGroup.Inactive):
        palette.setColor(group, QPalette.ColorRole.Window, bg)
        palette.setColor(group, QPalette.ColorRole.WindowText, text)
        palette.setColor(group, QPalette.ColorRole.Base, surface)
        palette.setColor(group, QPalette.ColorRole.AlternateBase, alt_surface)
        palette.setColor(group, QPalette.ColorRole.ToolTipBase, QColor("#0F172A"))
        palette.setColor(group, QPalette.ColorRole.ToolTipText, QColor("#FFFFFF"))
        palette.setColor(group, QPalette.ColorRole.PlaceholderText, QColor("#64748B"))
        palette.setColor(group, QPalette.ColorRole.Text, text)
        palette.setColor(group, QPalette.ColorRole.Button, button)
        palette.setColor(group, QPalette.ColorRole.ButtonText, text)
        palette.setColor(group, QPalette.ColorRole.BrightText, surface)
        palette.setColor(group, QPalette.ColorRole.Highlight, highlight_soft)
        palette.setColor(group, QPalette.ColorRole.HighlightedText, text)
        palette.setColor(group, QPalette.ColorRole.Link, highlight)

    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, muted)
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, muted)
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, muted)
    return palette


def apply_app_theme(app: QApplication) -> None:
    """Применяет стиль Fusion, принудительную светлую схему, палитру и QSS."""
    app.setStyle("Fusion")
    hints = app.styleHints()
    if hasattr(hints, "setColorScheme"):
        hints.setColorScheme(Qt.ColorScheme.Light)
    app.setPalette(build_light_palette())
    app.setStyleSheet(APP_STYLESHEET)
