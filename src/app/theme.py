APP_STYLE = """
QMainWindow, QWidget {
    background-color: #111827;
    color: white;
}

QLabel {
    color: #B58AD8;
    font-size: 12pt;
}

QPushButton {
    background-color: #8BC5FF;
    color: black;
    border-radius: 5px;
    padding: 6px;
}

QPushButton:hover {
    background-color: #A7D4FF;
}

QListWidget {
    background-color: #1E293B;
    border: 1px solid #334155;
}

QTextEdit {
    background-color: #1E293B;
    color: #E5E7EB;
    border: 1px solid #334155;
    border-radius: 5px;
    padding: 6px;
}

QToolButton#CollapsibleHeader {
    background-color: #1E293B;
    color: #E5E7EB;
    border: 1px solid #334155;
    border-radius: 5px;
    padding: 8px;
    font-size: 11pt;
    font-weight: bold;
    text-align: left;
}

QToolButton#CollapsibleHeader:hover {
    background-color: #273449;
    border-color: #8BC5FF;
}

QToolButton#CollapsibleHeader:checked {
    color: #8BC5FF;
    border-bottom-left-radius: 0px;
    border-bottom-right-radius: 0px;
}

QFrame#CollapsibleContent {
    background-color: #172033;
    border-left: 1px solid #334155;
    border-right: 1px solid #334155;
    border-bottom: 1px solid #334155;
    border-bottom-left-radius: 5px;
    border-bottom-right-radius: 5px;
}

"""
