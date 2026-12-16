COLOR_BG_MAIN = "#FFFFFF"
COLOR_BG_ACCENT = "#D2F6E7"
COLOR_HIGHLIGHT = "#70B2AF"
COLOR_OUT_OF_STOCK = "#FF8080"
COLOR_OLD_PRICE = "#FF0000"
COLOR_NEW_PRICE = "#000000"

FONT_FAMILY = "Calibri"

APP_STYLE = f"""
QWidget {{
    background-color: {COLOR_BG_MAIN};
    font-family: "{FONT_FAMILY}";
    font-size: 14px;
    color: #000000;
}}
QLabel {{
    font-family: "{FONT_FAMILY}";
    background-color: transparent;
}}
QLabel#TitleLabel {{
    font-family: "{FONT_FAMILY}";
    font-size: 22px;
    font-weight: bold;
}}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {{
    font-family: "{FONT_FAMILY}";
    padding: 6px;
    border: 1px solid #888888;
    border-radius: 4px;
    font-size: 14px;
    background-color: white;
}}
QPushButton {{
    font-family: "{FONT_FAMILY}";
    background-color: {COLOR_HIGHLIGHT};
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    font-size: 14px;
    font-weight: bold;
}}
QPushButton:hover {{
    background-color: #5a9b98;
}}
QPushButton#GuestButton {{
    background-color: {COLOR_BG_ACCENT};
    color: black;
}}
QTableWidget {{
    font-family: "{FONT_FAMILY}";
    background-color: {COLOR_BG_MAIN};
    gridline-color: #CCCCCC;
    font-size: 14px;
}}
QHeaderView::section {{
    font-family: "{FONT_FAMILY}";
    background-color: {COLOR_BG_ACCENT};
    padding: 6px;
    border: 1px solid #CCCCCC;
    font-weight: bold;
    font-size: 14px;
}}
"""





MODERN_STYLE = """
QWidget {
    font-family: "Calibri";
    font-size: 15px;
    color: #203B39;
}

QMainWindow, QDialog {
    background-color: #FFFFFF;
}

QLabel {
    background-color: transparent;
}

QPushButton {
    background-color: #70B2AF;
    color: #173B39;
    border: 1px solid #70B2AF;
    border-radius: 9px;
    padding: 10px 20px;
    font-weight: bold;
    min-height: 24px;
}

QPushButton:hover {
    background-color: #92CBC8;
    border-color: #529895;
}

QPushButton:pressed {
    background-color: #529895;
}

QPushButton:disabled {
    background-color: #E5E9E8;
    color: #929C9B;
    border-color: #E5E9E8;
}

QLineEdit, QComboBox, QSpinBox, QDateEdit {
    background-color: #FFFFFF;
    border: 1px solid #B9D5D1;
    border-radius: 8px;
    padding: 9px 12px;
    min-height: 24px;
    selection-background-color: #70B2AF;
}

QLineEdit:focus, QComboBox:focus,
QSpinBox:focus, QDateEdit:focus {
    border: 2px solid #70B2AF;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1px solid #70B2AF;
    selection-background-color: #D2F6E7;
    selection-color: #203B39;
    padding: 5px;
}

QTableWidget, QTableView {
    background-color: #FFFFFF;
    alternate-background-color: #F1FAF6;
    border: 1px solid #B9D5D1;
    border-radius: 8px;
    gridline-color: #DFEAE7;
    selection-background-color: #D2F6E7;
    selection-color: #203B39;
}

QTableWidget::item {
    padding: 8px;
}

QHeaderView::section {
    background-color: #D2F6E7;
    color: #203B39;
    border: none;
    padding: 12px;
    font-weight: bold;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    background-color: #F0F5F3;
    width: 10px;
    border-radius: 5px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background-color: #70B2AF;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #529895;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: transparent;
}

QGroupBox {
    border: 1px solid #B9D5D1;
    border-radius: 10px;
    margin-top: 15px;
    padding: 15px;
    font-weight: bold;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0px 5px;
}

QToolTip {
    background-color: #D2F6E7;
    color: #203B39;
    border: 1px solid #70B2AF;
    padding: 6px;
}
"""
