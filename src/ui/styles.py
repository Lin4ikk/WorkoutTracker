"""Светлая высококонтрастная тема оформления (палитра + QSS) для Windows/Qt6."""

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
    background-color: #EEF3F9;
    color: #0F172A;
}

QFrame#HeaderBar {
    background-color: #FFFFFF;
    border: 1px solid #DCE5F2;
    border-radius: 12px;
}

QLabel#HeaderTitle {
    color: #0F172A;
    font-size: 18px;
    font-weight: 700;
}

QLabel#HeaderSubtitle {
    color: #475569;
    font-size: 12px;
}

QLabel#GoalBadge {
    background-color: #EFF6FF;
    color: #1D4ED8;
    border: 1px solid #BFDBFE;
    border-radius: 14px;
    padding: 5px 14px;
    font-size: 12px;
    font-weight: 700;
}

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
    border-top: 1px solid #DCE5F2;
    padding: 3px 10px;
    font-size: 12px;
}

QTabWidget::pane {
    border: 1px solid #DCE5F2;
    border-radius: 12px;
    background-color: #FFFFFF;
    top: -1px;
    padding: 12px;
}

QTabBar::tab {
    background-color: #E2E8F0;
    color: #334155;
    padding: 10px 20px;
    margin-right: 6px;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    font-weight: 600;
}

QTabBar::tab:selected {
    background-color: #FFFFFF;
    color: #1D4ED8;
    border: 1px solid #DCE5F2;
    border-bottom: 2px solid #FFFFFF;
}

QTabBar::tab:hover:!selected {
    background-color: #EDF2F7;
    color: #0F172A;
}

QFrame#Card {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
}

QFrame#KpiCard {
    background-color: #FFFFFF;
    border: 1px solid #DCE5F2;
    border-radius: 10px;
}

QLabel {
    color: #0F172A;
    background-color: transparent;
}

QLabel#MutedLabel {
    color: #475569;
    font-size: 12px;
}

QLabel#KpiTitle {
    color: #64748B;
    font-size: 12px;
    font-weight: 600;
}

QLabel#KpiValue {
    color: #0F172A;
    font-size: 21px;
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
    border: 1px solid #DCE5F2;
    border-radius: 10px;
    margin-top: 14px;
    padding: 14px 12px 12px 12px;
    font-weight: 700;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    padding: 2px 8px;
    background-color: #FFFFFF;
    color: #1E293B;
    border-radius: 4px;
}

QRadioButton, QCheckBox {
    color: #0F172A;
    background-color: transparent;
    spacing: 8px;
    padding: 4px 2px;
    font-weight: 600;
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

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QPlainTextEdit {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 5px 10px;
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

QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F8FAFC;
    color: #0F172A;
    gridline-color: #E2E8F0;
    border: 1px solid #DCE5F2;
    border-radius: 10px;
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
    background-color: #F1F5F9;
    color: #1E293B;
    padding: 9px 10px;
    border: none;
    border-right: 1px solid #E2E8F0;
    border-bottom: 1px solid #CBD5E1;
    font-weight: 700;
}

QTableCornerButton::section {
    background-color: #F1F5F9;
    border: none;
    border-bottom: 1px solid #CBD5E1;
}

QScrollBar:vertical {
    background-color: #F1F5F9;
    width: 10px;
    border-radius: 5px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background-color: #CBD5E1;
    border-radius: 5px;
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
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    background-color: #E2E8F0;
    color: #0F172A;
    text-align: center;
    font-weight: 700;
    min-height: 22px;
}

QProgressBar::chunk {
    background-color: #059669;
    border-radius: 7px;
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
    bg = QColor("#EEF3F9")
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
