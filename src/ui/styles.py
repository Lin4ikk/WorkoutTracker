"""Современная высококонтрастная тема оформления (палитра + QSS) для Windows/Qt6."""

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
    background-color: #F4F7FB;
    color: #0F172A;
}

/* ---------- Боковая панель навигации ---------- */
QFrame#Sidebar {
    background-color: #0F172A;
    border-right: 1px solid #1E293B;
}

QLabel#BrandTitle {
    color: #FFFFFF;
    font-size: 15px;
    font-weight: 700;
}

QLabel#BrandSub {
    color: #94A3B8;
    font-size: 11px;
}

QLabel#SidebarSection {
    color: #64748B;
    font-size: 11px;
    font-weight: 700;
    padding-left: 6px;
}

QPushButton#NavButton {
    background-color: transparent;
    color: #CBD5E1;
    border: none;
    border-radius: 10px;
    padding: 11px 14px;
    text-align: left;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#NavButton:hover {
    background-color: #1E293B;
    color: #FFFFFF;
}

QPushButton#NavButton:checked {
    background-color: #2563EB;
    color: #FFFFFF;
}

QFrame#SidebarCard {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 12px;
}

QLabel#SidebarCardCaption {
    color: #94A3B8;
    font-size: 10px;
    font-weight: 700;
}

QLabel#SidebarCardGoal {
    color: #FFFFFF;
    font-size: 15px;
    font-weight: 700;
}

QLabel#SidebarCardMeta {
    color: #CBD5E1;
    font-size: 12px;
}

QPushButton#SidebarActionBtn {
    background-color: #334155;
    color: #F8FAFC;
    border: 1px solid #475569;
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 12px;
    font-weight: 600;
}

QPushButton#SidebarActionBtn:hover {
    background-color: #475569;
    color: #FFFFFF;
}

/* ---------- Меню и статус-бар ---------- */
QMenuBar {
    background-color: #FFFFFF;
    color: #0F172A;
    border-bottom: 1px solid #E2E8F0;
    padding: 2px 6px;
}

QMenuBar::item {
    background-color: transparent;
    color: #0F172A;
    padding: 6px 12px;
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
    padding: 7px 20px;
    border-radius: 5px;
}

QMenu::item:selected {
    background-color: #DBEAFE;
    color: #1E3A8A;
}

QStatusBar {
    background-color: #FFFFFF;
    color: #475569;
    border-top: 1px solid #E2E8F0;
    padding: 3px 12px;
    font-size: 12px;
}

/* ---------- Заголовки страниц и карточки ---------- */
QLabel#PageTitle {
    color: #0F172A;
    font-size: 21px;
    font-weight: 700;
}

QLabel#PageSubtitle {
    color: #64748B;
    font-size: 12px;
}

QFrame#Card {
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
    font-size: 12px;
    font-weight: 600;
}

QLabel#KpiValue {
    color: #0F172A;
    font-size: 20px;
    font-weight: 700;
}

QLabel#SectionTitle {
    color: #0F172A;
    font-size: 15px;
    font-weight: 700;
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
    border-radius: 4px;
}

QRadioButton, QCheckBox {
    color: #0F172A;
    background-color: transparent;
    spacing: 8px;
    padding: 2px;
    font-weight: 700;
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

QPushButton:pressed {
    background-color: #CBD5E1;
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

/* ---------- Таблицы ---------- */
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
    padding: 10px 10px;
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

QSplitter::handle {
    background-color: #E2E8F0;
    height: 4px;
    border-radius: 2px;
    margin: 4px 0;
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
    bg = QColor("#F4F7FB")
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
