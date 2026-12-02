APP_STYLE = """

/* =========================================================
   GLOBAL
   ========================================================= */

QMainWindow,
QWidget {
    background-color: #111827;
    color: #E5E7EB;
    font-family: "Segoe UI";
    font-size: 10pt;
}


/* =========================================================
   LABELS
   ========================================================= */

QLabel {
    color: #D7DEE9;
    font-size: 9.5pt;
}


/* =========================================================
   STANDARD BUTTONS
   ========================================================= */

QPushButton {
    background-color: #20324A;
    color: #DCEEFF;

    border: 1px solid #426487;
    border-radius: 4px;

    padding: 4px 8px;

    min-height: 20px;

    font-size: 9pt;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #294362;
    border-color: #8BC5FF;
}

QPushButton:pressed {
    background-color: #18283C;
}

QPushButton:disabled {
    background-color: #1B2432;
    color: #677386;
    border-color: #323D4D;
}


/* =========================================================
   COLLAPSIBLE SECTION HEADERS
   ========================================================= */

QToolButton#CollapsibleHeader {
    background-color: #182233;

    color: #C9D8EA;

    border: 1px solid #2E4058;
    border-radius: 4px;

    padding: 5px 7px;

    font-size: 9.5pt;
    font-weight: 600;

    text-align: left;
}

QToolButton#CollapsibleHeader:hover {
    background-color: #202E43;
    color: #8BC5FF;
    border-color: #54799C;
}

QToolButton#CollapsibleHeader:checked {
    background-color: #1D2A3E;
    color: #8BC5FF;

    border-bottom-left-radius: 0px;
    border-bottom-right-radius: 0px;
}


/* =========================================================
   COLLAPSIBLE CONTENT
   ========================================================= */

QFrame#CollapsibleContent {
    background-color: #141E2E;

    border-left: 1px solid #2E4058;
    border-right: 1px solid #2E4058;
    border-bottom: 1px solid #2E4058;

    border-bottom-left-radius: 4px;
    border-bottom-right-radius: 4px;
}


/* =========================================================
   LISTS / TABLES
   ========================================================= */

QListWidget,
QTableWidget {
    background-color: #151F2E;
    color: #E5E7EB;

    border: 1px solid #2E4058;
    border-radius: 4px;

    alternate-background-color: #182437;

    selection-background-color: #294A69;
    selection-color: white;
}

QListWidget::item {
    padding: 3px 4px;
}


/* =========================================================
   TABLE HEADERS
   ========================================================= */

QHeaderView::section {
    background-color: #1B293C;
    color: #BFD5EA;

    border: none;
    border-right: 1px solid #31465E;
    border-bottom: 1px solid #31465E;

    padding: 4px;

    font-size: 9pt;
    font-weight: 600;
}


/* =========================================================
   TEXT / NUMBER INPUTS
   ========================================================= */

QDoubleSpinBox,
QSpinBox,
QLineEdit,
QComboBox {
    background-color: #172235;
    color: #E5E7EB;

    border: 1px solid #354B66;
    border-radius: 3px;

    padding: 3px 5px;

    min-height: 20px;

    font-size: 9pt;
}

QDoubleSpinBox:focus,
QSpinBox:focus,
QLineEdit:focus,
QComboBox:focus {
    border-color: #8BC5FF;
}


/* =========================================================
   COMBO BOX
   ========================================================= */

QComboBox::drop-down {
    border: none;
    width: 18px;
}

QComboBox QAbstractItemView {
    background-color: #172235;
    color: #E5E7EB;

    border: 1px solid #426487;

    selection-background-color: #294A69;
}


/* =========================================================
   CHECKBOXES
   ========================================================= */

QCheckBox {
    color: #D7DEE9;

    spacing: 6px;

    font-size: 9pt;
}

QCheckBox::indicator {
    width: 14px;
    height: 14px;
}


/* =========================================================
   SLIDERS
   ========================================================= */

QSlider::groove:horizontal {
    height: 4px;

    background-color: #27364A;

    border-radius: 2px;
}

QSlider::handle:horizontal {
    width: 12px;
    height: 12px;

    margin: -4px 0px;

    background-color: #8BC5FF;

    border: 1px solid #B8DCFF;
    border-radius: 6px;
}

QSlider::sub-page:horizontal {
    background-color: #7A4D6D;

    border-radius: 2px;
}


/* =========================================================
   METADATA / TEXT BOXES
   ========================================================= */

QTextEdit {
    background-color: #151F2E;
    color: #CFD8E6;

    border: 1px solid #2E4058;
    border-radius: 4px;

    padding: 4px;

    font-size: 8.5pt;
}


/* =========================================================
   PROJECT / FIGURE TABS
   ========================================================= */

QTabWidget::pane {
    border: 1px solid #25364B;
}

QTabBar::tab {
    background-color: #182335;
    color: #9FAEC1;

    border: 1px solid #283A50;
    border-bottom: none;

    padding: 5px 11px;

    min-width: 85px;

    font-size: 9pt;
}

QTabBar::tab:selected {
    background-color: #22334A;
    color: #8BC5FF;

    border-top: 2px solid #7A4D6D;
}

QTabBar::tab:hover {
    background-color: #1E2E43;
    color: #CBE6FF;
}


/* =========================================================
   SCROLL BARS
   ========================================================= */

QScrollBar:vertical {
    background-color: #111827;

    width: 9px;

    margin: 0px;
}

QScrollBar::handle:vertical {
    background-color: #354B66;

    border-radius: 4px;

    min-height: 22px;
}

QScrollBar::handle:vertical:hover {
    background-color: #527296;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}


/* =========================================================
   TOOLBAR
   ========================================================= */

QToolBar {
    background-color: #101725;

    border: none;
    border-bottom: 1px solid #28384D;

    spacing: 5px;
    padding: 3px;
}

"""
