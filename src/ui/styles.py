"""Единая светлая тема оформления (QSS) для приложения."""

APP_STYLESHEET = """
QMainWindow, QDialog {
    background-color: #F3F6FB;
    color: #0F172A;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}

QTabWidget::pane {
    border: 1px solid #CBD5E1;
    border-radius: 10px;
    background-color: #FFFFFF;
    top: -1px;
    padding: 8px;
}

QTabBar::tab {
    background-color: #E2E8F0;
    color: #334155;
    padding: 9px 18px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-weight: 600;
}

QTabBar::tab:selected {
    background-color: #FFFFFF;
    color: #1D4ED8;
    border: 1px solid #CBD5E1;
    border-bottom: 2px solid #FFFFFF;
}

QTabBar::tab:hover:!selected {
    background-color: #EDF2F7;
}

QFrame#Card {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
}

QFrame#KpiCard {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 8px;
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

QPushButton {
    background-color: #E2E8F0;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px 14px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #CBD5E1;
}

QPushButton:disabled {
    background-color: #F1F5F9;
    color: #94A3B8;
}

QPushButton#PrimaryButton {
    background-color: #2563EB;
    color: #FFFFFF;
    border: none;
}

QPushButton#PrimaryButton:hover {
    background-color: #1D4ED8;
}

QPushButton#SuccessButton {
    background-color: #059669;
    color: #FFFFFF;
    border: none;
}

QPushButton#SuccessButton:hover {
    background-color: #047857;
}

QPushButton#DangerButton {
    background-color: #DC2626;
    color: #FFFFFF;
    border: none;
}

QPushButton#DangerButton:hover {
    background-color: #B91C1C;
}

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit, QPlainTextEdit {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 5px 8px;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus {
    border: 1px solid #2563EB;
}

QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F8FAFC;
    gridline-color: #E2E8F0;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    selection-background-color: #DBEAFE;
    selection-color: #0F172A;
}

QHeaderView::section {
    background-color: #F1F5F9;
    color: #334155;
    padding: 7px 8px;
    border: none;
    border-bottom: 1px solid #CBD5E1;
    font-weight: 700;
}

QProgressBar {
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    background-color: #E2E8F0;
    text-align: center;
    font-weight: 600;
    min-height: 20px;
}

QProgressBar::chunk {
    background-color: #059669;
    border-radius: 5px;
}
"""
