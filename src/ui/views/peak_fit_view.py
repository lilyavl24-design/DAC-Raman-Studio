from PySide6.QtWidgets import (
    QLabel,
    QVBoxLayout,
    QWidget,
)


class PeakFitView(QWidget):

    def __init__(
        self,
        model,
        parent=None
    ):
        super().__init__(parent)

        self.model = model

        layout = QVBoxLayout(self)

        title = QLabel(
            "Peak Fitting"
        )

        title.setStyleSheet(
            "font-size: 16pt; font-weight: bold;"
        )

        layout.addWidget(
            title
        )

        description = QLabel(
            "Gaussian, Lorentzian, and "
            "pseudo-Voigt fitting will be "
            "implemented here."
        )

        description.setWordWrap(
            True
        )

        layout.addWidget(
            description
        )

        layout.addStretch()
