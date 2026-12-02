from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QToolButton,
    QVBoxLayout,
    QWidget,
)


class CollapsibleSection(QWidget):

    def __init__(
        self,
        title,
        parent=None,
        expanded=False
    ):
        super().__init__(parent)

        self.header_button = QToolButton()

        self.header_button.setText(title)
        self.header_button.setCheckable(True)
        self.header_button.setChecked(expanded)

        self.header_button.setToolButtonStyle(
            Qt.ToolButtonTextBesideIcon
        )

        self.header_button.setArrowType(
            Qt.DownArrow
            if expanded
            else Qt.RightArrow
        )

        self.header_button.setObjectName(
            "CollapsibleHeader"
        )

        self.content_widget = QFrame()

        self.content_widget.setObjectName(
            "CollapsibleContent"
        )

        self.content_layout = QVBoxLayout(
            self.content_widget
        )

        self.content_layout.setContentsMargins(
            10,
            8,
            10,
            10
        )

        self.content_layout.setSpacing(7)

        self.content_widget.setVisible(
            expanded
        )

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            0,
            0,
            0,
            0
        )

        main_layout.setSpacing(0)

        main_layout.addWidget(
            self.header_button
        )

        main_layout.addWidget(
            self.content_widget
        )

        self.header_button.toggled.connect(
            self.set_expanded
        )

    def add_widget(self, widget):

        self.content_layout.addWidget(
            widget
        )

    def add_layout(self, layout):

        self.content_layout.addLayout(
            layout
        )

    def add_stretch(self):

        self.content_layout.addStretch()

    def set_expanded(self, expanded):

        self.content_widget.setVisible(
            expanded
        )

        self.header_button.setArrowType(
            Qt.DownArrow
            if expanded
            else Qt.RightArrow
        )

    def is_expanded(self):

        return self.header_button.isChecked()
